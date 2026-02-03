#!/usr/bin/env python3
"""
论文筛选和合并工具

功能：
1. 从多个 YAML 检索结果文件中读取论文数据
2. 根据优先级（p0/p1/p2）筛选论文
3. 将中文和英文论文分别合并到单独的文件
4. 支持按优先级范围筛选（默认 p0+p1，不够时添加 p2）
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Literal, Optional

import yaml
from rich.console import Console
from rich.table import Table

# 类型定义
Priority = Literal["p0", "p1", "p2", None]
Language = Literal["zh", "en"]


class Paper:
    """论文数据类"""

    def __init__(self, data: dict, source_file: str):
        self.data = data
        self.source_file = source_file
        self.title = data.get("title", "")
        self.url = data.get("url", "")
        self.journal = data.get("journal", "")
        self.priority: Priority = data.get("priority", None)

        # 检测语言
        self.language = self._detect_language()

        # 获取详细信息
        self.detail = data.get("detail", {})
        self.abstract = self.detail.get("abstract", "")
        self.year = self.detail.get("year", "")
        self.download_count = self.detail.get("download_count", "0")

    def _detect_language(self) -> Language:
        """检测论文语言"""
        # 简单检测：检查标题是否包含中文字符
        if any("\u4e00" <= char <= "\u9fff" for char in self.title):
            return "zh"
        return "en"

    def has_priority(self, priorities: List[Priority]) -> bool:
        """检查论文是否属于指定优先级"""
        if self.priority is None:
            return False
        return self.priority in priorities

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "title": self.title,
            "url": self.url,
            "journal": self.journal,
            "priority": self.priority,
            "language": self.language,
            "detail": self.detail,
        }


class PaperFilter:
    """论文筛选器"""

    def __init__(self, planning_dir: Path, target_count: int = 20):
        self.planning_dir = Path(planning_dir)
        self.target_count = target_count
        self.console = Console()
        self.papers: List[Paper] = []

    def load_yaml_files(self, pattern: str = "search-results-*.yaml"):
        """加载所有 YAML 检索结果文件"""
        yaml_files = sorted(self.planning_dir.glob(pattern))

        self.console.print(f"[cyan]找到 {len(yaml_files)} 个检索结果文件[/cyan]")

        for yaml_file in yaml_files:
            self._load_yaml_file(yaml_file)

        self.console.print(f"[green]共加载 {len(self.papers)} 篇论文[/green]")

    def _load_yaml_file(self, yaml_file: Path):
        """加载单个 YAML 文件"""
        try:
            with open(yaml_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)

            if not data:
                return

            search_expressions = data.get("search_expressions", [])
            for expr in search_expressions:
                articles = expr.get("articles", [])
                for article in articles:
                    paper = Paper(article, yaml_file.name)
                    self.papers.append(paper)

        except Exception as e:
            self.console.print(
                f"[red]加载文件 {yaml_file.name} 时出错: {e}[/red]"
            )

    def add_priorities_interactive(self):
        """交互式为论文添加优先级"""
        if not self.papers:
            self.console.print("[yellow]没有论文需要处理[/yellow]")
            return

        self.console.print(
            "\n[cyan]为论文添加优先级 (p0=高优先级, p1=中优先级, p2=低优先级, s=跳过)[/cyan]"
        )
        self.console.print("[dim]输入规则：单篇 'p0' 或多篇 'p0,p1,p2,s' (按顺序分配)[/dim]\n")

        for i, paper in enumerate(self.papers):
            # 如果已有优先级则跳过
            if paper.priority:
                continue

            # 显示论文信息
            self.console.print(f"[bright_blue][{i + 1}/{len(self.papers)}][/bright_blue]")
            self.console.print(f"  [white]标题:[/white] {paper.title[:80]}...")
            self.console.print(f"  [dim]期刊:[/dim] {paper.journal}")
            if paper.download_count:
                self.console.print(f"  [dim]下载量:[/dim] {paper.download_count}")

            # 获取用户输入
            while True:
                response = input(
                    self.console.render_str(
                        "[yellow]优先级>[/yellow] "
                    ).plain
                ).strip()

                if not response:
                    response = "s"  # 默认跳过

                # 处理批量输入
                priorities = response.split(",")

                # 为当前论文分配优先级
                current_p = priorities[0].strip().lower()
                if current_p in ["p0", "p1", "p2"]:
                    paper.priority = current_p
                    self.console.print(f"[green]✓ 已设置为 {current_p}[/green]\n")
                    break
                elif current_p == "s":
                    self.console.print("[dim]⊘ 已跳过\n[/dim]")
                    break
                else:
                    self.console.print(
                        "[red]无效输入，请使用 p0/p1/p2 或 s 跳过[/red]"
                    )

    def filter_by_priority(
        self, language: Language, priorities: List[Priority]
    ) -> List[Paper]:
        """按语言和优先级筛选论文"""
        filtered = [
            p
            for p in self.papers
            if p.language == language and p.has_priority(priorities)
        ]

        # 按优先级排序
        priority_order = {"p0": 0, "p1": 1, "p2": 2}
        filtered.sort(key=lambda x: priority_order.get(x.priority, 999))

        return filtered

    def auto_expand_priorities(
        self, language: Language, initial: List[Priority] = None
    ) -> List[Paper]:
        """自动扩展优先级范围以满足目标数量"""
        if initial is None:
            initial = ["p0", "p1"]

        # 先用初始优先级筛选
        papers = self.filter_by_priority(language, initial)

        # 如果数量不足，添加 p2
        if len(papers) < self.target_count and "p2" not in initial:
            self.console.print(
                f"[yellow]{language.upper()} 论文数量不足 ({len(papers)}/{self.target_count})，"
                f"添加 p2 级别论文...[/yellow]"
            )
            papers = self.filter_by_priority(language, initial + ["p2"])

        return papers[: self.target_count]

    def save_filtered_papers(
        self, language: Language, papers: List[Paper], output_file: Path
    ):
        """保存筛选后的论文到 YAML 文件"""
        output_data = {
            "metadata": {
                "language": language,
                "total": len(papers),
                "priorities": list(set(p.priority for p in papers if p.priority)),
                "source_files": list(set(p.source_file for p in papers)),
            },
            "papers": [p.to_dict() for p in papers],
        }

        with open(output_file, "w", encoding="utf-8") as f:
            yaml.dump(
                output_data, f, allow_unicode=True, sort_keys=False, default_flow_style=False
            )

        self.console.print(
            f"[green]✓ 已保存 {len(papers)} 篇{language.upper()}论文到 {output_file}[/green]"
        )

    def print_summary(self):
        """打印统计摘要"""
        zh_count = sum(1 for p in self.papers if p.language == "zh")
        en_count = sum(1 for p in self.papers if p.language == "en")
        p0_count = sum(1 for p in self.papers if p.priority == "p0")
        p1_count = sum(1 for p in self.papers if p.priority == "p1")
        p2_count = sum(1 for p in self.papers if p.priority == "p2")
        none_count = sum(1 for p in self.papers if p.priority is None)

        table = Table(title="论文统计摘要")
        table.add_column("分类", style="cyan")
        table.add_column("数量", style="green")

        table.add_row("中文论文", str(zh_count))
        table.add_row("英文论文", str(en_count))
        table.add_row("P0 优先级", str(p0_count))
        table.add_row("P1 优先级", str(p1_count))
        table.add_row("P2 优先级", str(p2_count))
        table.add_row("未评级", str(none_count))
        table.add_row("总计", str(len(self.papers)))

        self.console.print(table)


def main():
    parser = argparse.ArgumentParser(
        description="论文筛选和合并工具", formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "-d",
        "--dir",
        type=str,
        default="planning",
        help="检索结果目录路径（相对于当前目录或绝对路径）",
    )
    parser.add_argument(
        "-n",
        "--number",
        type=int,
        default=20,
        help="每种语言的目标论文数量（默认：20）",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="输出目录路径（默认与输入目录相同）",
    )
    parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="交互式为论文添加优先级",
    )
    parser.add_argument(
        "-p",
        "--priorities",
        type=str,
        default="p0,p1",
        help="初始优先级范围，逗号分隔（默认：p0,p1）",
    )
    parser.add_argument(
        "--no-expand",
        action="store_true",
        help="不自动扩展到 p2 优先级",
    )

    args = parser.parse_args()

    console = Console()

    # 解析路径
    planning_dir = Path(args.dir)
    if not planning_dir.is_absolute():
        planning_dir = Path.cwd() / planning_dir

    output_dir = Path(args.output) if args.output else planning_dir

    # 检查目录
    if not planning_dir.exists():
        console.print(f"[red]错误: 目录不存在: {planning_dir}[/red]")
        sys.exit(1)

    # 初始化筛选器
    pf = PaperFilter(planning_dir, target_count=args.number)

    # 加载 YAML 文件
    pf.load_yaml_files()

    # 交互式添加优先级
    if args.interactive:
        pf.add_priorities_interactive()
        pf.print_summary()

    # 解析优先级
    priorities = [p.strip() for p in args.priorities.split(",") if p.strip()]

    # 筛选和保存中文论文
    console.print("\n[cyan]处理中文论文...[/cyan]")
    if args.no_expand:
        zh_papers = pf.filter_by_priority("zh", priorities)
    else:
        zh_papers = pf.auto_expand_priorities("zh", priorities)

    if zh_papers:
        zh_output = output_dir / "filtered-papers-zh.yaml"
        pf.save_filtered_papers("zh", zh_papers, zh_output)
    else:
        console.print("[yellow]没有找到符合条件的中文论文[/yellow]")

    # 筛选和保存英文论文
    console.print("\n[cyan]处理英文论文...[/cyan]")
    if args.no_expand:
        en_papers = pf.filter_by_priority("en", priorities)
    else:
        en_papers = pf.auto_expand_priorities("en", priorities)

    if en_papers:
        en_output = output_dir / "filtered-papers-en.yaml"
        pf.save_filtered_papers("en", en_papers, en_output)
    else:
        console.print("[yellow]没有找到符合条件的英文论文[/yellow]")

    console.print("\n[green]✓ 处理完成！[/green]")


if __name__ == "__main__":
    main()
