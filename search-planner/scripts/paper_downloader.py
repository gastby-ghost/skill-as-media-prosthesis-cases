#!/usr/bin/env python3
"""
论文下载助手

使用 Playwright 打开论文 URL，辅助用户下载 PDF。

功能：
1. 从筛选后的 YAML 文件读取论文列表
2. 使用 Playwright 为每篇论文打开一个浏览器标签页
3. 用户手动点击下载链接并处理反爬
4. 监控下载目录，将下载的文件统一移动到指定位置
5. 跟踪已下载的论文
"""

import asyncio
import json
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urlparse

import yaml
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table


class PaperDownloadHelper:
    """论文下载助手"""

    def __init__(
        self,
        input_file: Path,
        download_dir: Path,
        headless: bool = False,
        browser_type: str = "chromium",
        batch_size: int = 5,
    ):
        self.input_file = Path(input_file)
        self.download_dir = Path(download_dir)
        self.headless = headless
        self.browser_type = browser_type
        self.batch_size = batch_size
        self.console = Console()

        self.papers: List[Dict] = []
        self.downloaded_files: Dict[str, Path] = {}

        # 确保下载目录存在
        self.download_dir.mkdir(parents=True, exist_ok=True)

    def load_papers(self):
        """从 YAML 文件加载论文列表"""
        if not self.input_file.exists():
            self.console.print(f"[red]错误: 文件不存在: {self.input_file}[/red]")
            sys.exit(1)

        with open(self.input_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # 兼容两种格式：
        # 1. 字典格式（旧）: {papers: [...], metadata: {...}}
        # 2. 列表格式（新）: 直接的论文列表 [...]
        if isinstance(data, dict):
            self.papers = data.get("papers", [])
            metadata = data.get("metadata", {})
        elif isinstance(data, list):
            self.papers = data
            metadata = {}
        else:
            self.console.print(f"[red]错误: 不支持的 YAML 格式[/red]")
            sys.exit(1)

        # 统计等级信息
        grade_counts = {}
        for paper in self.papers:
            grade = paper.get('grade', 'N/A')
            grade_counts[grade] = grade_counts.get(grade, 0) + 1

        grade_info = ', '.join([f"{k}: {v}" for k, v in sorted(grade_counts.items())])

        self.console.print(
            Panel(
                f"[green]论文数量:[/green] {len(self.papers)}\n"
                f"[green]等级分布:[/green] {grade_info}",
                title="[cyan]加载论文列表[/cyan]",
            )
        )

    def print_paper_list(self):
        """打印论文列表"""
        table = Table(title="待下载论文列表")
        table.add_column("序号", style="cyan", width=4)
        table.add_column("标题", style="white")
        table.add_column("期刊", style="yellow")
        table.add_column("等级", style="green")
        table.add_column("状态", style="blue")

        for i, paper in enumerate(self.papers, 1):
            status = "✓ 已下载" if paper.get("title") in self.downloaded_files else "待下载"
            title = paper.get("title", "")
            journal = paper.get("journal") or ""
            table.add_row(
                str(i),
                title[:50] + "..." if len(title) > 50 else title,
                journal[:30],
                paper.get("grade", "N/A"),
                status,
            )

        self.console.print(table)

    async def setup_browser(self) -> tuple[Browser, BrowserContext]:
        """设置浏览器"""
        playwright = await async_playwright().start()

        if self.browser_type == "chromium":
            browser = await playwright.chromium.launch(
                headless=self.headless,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                ],
            )
        elif self.browser_type == "firefox":
            browser = await playwright.firefox.launch(
                headless=self.headless,
                args=["--no-sandbox"],
            )
        else:  # webkit
            browser = await playwright.webkit.launch(headless=self.headless)

        # 设置下载上下文
        context = await browser.new_context(
            accept_downloads=True,
            viewport={"width": 1280, "height": 720},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ),
        )

        return browser, context

    async def open_batch(self, context: BrowserContext, papers: List[Dict], batch_num: int, total_batches: int) -> List[Page]:
        """打开一批论文页面"""
        pages: List[Page] = []

        self.console.print(
            f"\n[bold cyan]正在打开第 {batch_num}/{total_batches} 批论文 ({len(papers)} 篇)...[/bold cyan]"
        )

        for i, paper in enumerate(papers):
            url = paper.get("url", "")
            if not url:
                self.console.print(
                    f"[yellow]警告: 论文没有 URL，跳过[/yellow]"
                )
                continue

            try:
                page = await context.new_page()
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                pages.append(page)

                self.console.print(
                    f"[green]✓[/green] 已打开: {paper.get('title', '')[:50]}..."
                )

            except Exception as e:
                self.console.print(
                    f"[red]✗[/red] 打开失败: {paper.get('title', '')[:50]}... - {e}"
                )

        return pages

    async def monitor_downloads(self, context: BrowserContext, timeout: int = 300):
        """监控下载事件"""
        self.console.print(
            "\n[yellow]正在监控下载...请在浏览器中点击下载链接[/yellow]"
        )
        self.console.print(
            f"[dim]下载文件将保存到: {self.download_dir}[/dim]\n"
        )

        downloaded = 0
        target_downloads = len(self.papers)

        # 等待下载完成或超时
        start_time = asyncio.get_event_loop().time()

        while downloaded < target_downloads:
            # 检查超时
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > timeout:
                self.console.print(
                    f"[yellow]下载监控超时 ({timeout}秒)，已下载 {downloaded}/{target_downloads}[/yellow]"
                )
                break

            # 检查下载目录中的新文件
            for file in self.download_dir.iterdir():
                if file.is_file() and not file.name.startswith("."):
                    # 简单的文件名匹配（可以根据需要改进）
                    self.downloaded_files[file.stem] = file
                    downloaded = len(self.downloaded_files)
                    self.console.print(
                        f"[green]✓ 检测到下载: {file.name} ({downloaded}/{target_downloads})[/green]"
                    )

            await asyncio.sleep(1)

    async def download_interactive(self):
        """交互式下载流程（分批处理）"""
        browser, context = await self.setup_browser()

        try:
            # 将论文分批
            total_papers = len(self.papers)
            total_batches = (total_papers + self.batch_size - 1) // self.batch_size

            self.console.print(
                Panel(
                    f"[cyan]共 {total_papers} 篇论文，分 {total_batches} 批，每批 {self.batch_size} 个标签页[/cyan]\n\n"
                    f"[cyan]工作流程:[/cyan]\n"
                    f"1. 每批打开 {self.batch_size} 个浏览器标签页\n"
                    "2. 手动点击下载链接，处理反爬验证\n"
                    "3. 下载完成后输入 'next' 继续下一批\n"
                    "4. 输入 'skip' 跳过当前批，'done' 提前结束",
                    title="[bold]论文下载助手[/bold]",
                )
            )

            # 分批处理
            for batch_num in range(total_batches):
                start_idx = batch_num * self.batch_size
                end_idx = min(start_idx + self.batch_size, total_papers)
                batch_papers = self.papers[start_idx:end_idx]

                # 打开当前批次的页面
                pages = await self.open_batch(context, batch_papers, batch_num + 1, total_batches)

                if not pages:
                    self.console.print("[yellow]当前批次没有成功打开任何页面[/yellow]")
                    continue

                # 等待用户完成当前批次
                self.console.print(
                    f"\n[yellow]请在浏览器中手动下载 {len(pages)} 篇论文[/yellow]"
                )
                self.console.print(
                    f"[dim]下载目录: {self.download_dir}[/dim]"
                )

                while True:
                    try:
                        response = await asyncio.get_event_loop().run_in_executor(
                            None, input, "[yellow]完成后输入 'next' 继续，'skip' 跳过，'done' 结束>[/yellow] "
                        )

                        response = response.strip().lower()

                        if response == "next" or response == "n":
                            # 关闭当前批次的所有页面
                            for page in pages:
                                try:
                                    await page.close()
                                except:
                                    pass
                            break
                        elif response == "skip":
                            # 跳过当前批次
                            for page in pages:
                                try:
                                    await page.close()
                                except:
                                    pass
                            self.console.print("[yellow]已跳过当前批次[/yellow]")
                            break
                        elif response == "done":
                            # 结束全部下载
                            for page in pages:
                                try:
                                    await page.close()
                                except:
                                    pass
                            self.console.print("[cyan]提前结束下载[/cyan]")
                            return
                        else:
                            self.console.print(
                                "[yellow]命令: next/继续, skip/跳过, done/结束[/yellow]"
                            )
                    except EOFError:
                        # 非交互式环境，等待用户操作
                        self.console.print("[yellow]按 Ctrl+C 结束当前批次...[/yellow]")
                        try:
                            await asyncio.sleep(300)  # 等待5分钟
                        except asyncio.CancelledError:
                            pass
                        for page in pages:
                            try:
                                await page.close()
                            except:
                                pass
                        break

            # 最终状态
            self.console.print("\n[cyan bold]✓ 所有批次已完成！[/cyan bold]")
            self.console.print("\n[cyan]最终下载状态:[/cyan]")
            self.print_paper_list()

        finally:
            await browser.close()

    def save_download_record(self):
        """保存下载记录"""
        record_file = self.input_file.parent / f"{self.input_file.stem}-downloaded.json"

        record = {
            "downloaded_files": {
                title: str(path) for title, path in self.downloaded_files.items()
            },
            "total_downloaded": len(self.downloaded_files),
            "total_papers": len(self.papers),
        }

        with open(record_file, "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)

        self.console.print(
            f"[green]✓ 下载记录已保存到: {record_file}[/green]"
        )


async def main_async(args):
    """异步主函数"""
    helper = PaperDownloadHelper(
        input_file=args.input,
        download_dir=args.download_dir,
        headless=args.headless,
        browser_type=args.browser,
        batch_size=args.batch_size,
    )

    helper.load_papers()
    helper.print_paper_list()

    # 确认开始（除非使用了 --yes 参数）
    if not args.yes:
        try:
            response = input("\n[yellow]是否开始下载？(y/n): [/yellow]")
            if response.lower() != "y":
                print("已取消")
                return
        except EOFError:
            # 非交互式环境，自动开始
            print("\n[yellow]自动开始下载...[/yellow]")

    await helper.download_interactive()
    helper.save_download_record()


def main():
    """主函数入口"""
    import argparse

    parser = argparse.ArgumentParser(
        description="论文下载助手 - 使用 Playwright 辅助下载论文 PDF"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=str,
        required=True,
        help="筛选后的论文 YAML 文件路径",
    )
    parser.add_argument(
        "-d",
        "--download-dir",
        type=str,
        default="downloads",
        help="下载文件保存目录（默认：./downloads）",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="使用无头模式（不显示浏览器窗口）",
    )
    parser.add_argument(
        "-b",
        "--browser",
        type=str,
        choices=["chromium", "firefox", "webkit"],
        default="chromium",
        help="浏览器类型（默认：chromium）",
    )
    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="跳过确认，直接开始下载",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=5,
        help="每批打开的标签页数量（默认：5）",
    )

    args = parser.parse_args()

    # 运行异步主函数
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
