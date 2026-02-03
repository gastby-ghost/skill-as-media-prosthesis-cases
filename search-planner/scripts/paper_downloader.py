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
    ):
        self.input_file = Path(input_file)
        self.download_dir = Path(download_dir)
        self.headless = headless
        self.browser_type = browser_type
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

        self.papers = data.get("papers", [])
        metadata = data.get("metadata", {})

        self.console.print(
            Panel(
                f"[green]语言:[/green] {metadata.get('language', 'N/A')}\n"
                f"[green]论文数量:[/green] {len(self.papers)}\n"
                f"[green]优先级:[/green] {', '.join(metadata.get('priorities', []))}",
                title="[cyan]加载论文列表[/cyan]",
            )
        )

    def print_paper_list(self):
        """打印论文列表"""
        table = Table(title="待下载论文列表")
        table.add_column("序号", style="cyan", width=4)
        table.add_column("标题", style="white")
        table.add_column("期刊", style="yellow")
        table.add_column("优先级", style="green")
        table.add_column("状态", style="blue")

        for i, paper in enumerate(self.papers, 1):
            status = "✓ 已下载" if paper.get("title") in self.downloaded_files else "待下载"
            table.add_row(
                str(i),
                paper.get("title", "")[:50] + "..."
                if len(paper.get("title", "")) > 50
                else paper.get("title", ""),
                paper.get("journal", "")[:30],
                paper.get("priority", "N/A"),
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

    async def open_paper_pages(self, context: BrowserContext):
        """为每篇论文打开一个页面"""
        pages: List[Page] = []

        for i, paper in enumerate(self.papers):
            url = paper.get("url", "")
            if not url:
                self.console.print(
                    f"[yellow]警告: 论文 #{i + 1} 没有 URL，跳过[/yellow]"
                )
                continue

            try:
                page = await context.new_page()
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                pages.append(page)

                self.console.print(
                    f"[green]✓[/green] 已打开 [cyan]{i + 1}/{len(self.papers)}[/cyan]: "
                    f"{paper.get('title', '')[:50]}..."
                )

            except Exception as e:
                self.console.print(
                    f"[red]✗[/red] 打开论文 #{i + 1} 失败: {e}"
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
        """交互式下载流程"""
        browser, context = await self.setup_browser()

        try:
            # 打开所有论文页面
            pages = await self.open_paper_pages(context)

            if not pages:
                self.console.print("[yellow]没有成功打开任何页面[/yellow]")
                return

            # 显示说明
            self.console.print(
                Panel(
                    "[cyan]使用说明:[/cyan]\n"
                    "1. 浏览器窗口已打开，包含所有论文页面\n"
                    "2. 请在每个页面上手动点击下载链接\n"
                    "3. 处理可能出现的反爬验证\n"
                    "4. 下载完成后，输入 'done' 结束\n"
                    "5. 输入 'status' 查看下载状态",
                    title="[bold]下载助手[/bold]",
                )
            )

            # 监控下载
            monitor_task = asyncio.create_task(
                self.monitor_downloads(context, timeout=600)
            )

            # 等待用户输入
            while True:
                response = await asyncio.get_event_loop().run_in_executor(
                    None, input, "[yellow]下载助手>[/yellow] "
                )

                response = response.strip().lower()

                if response == "done":
                    monitor_task.cancel()
                    break
                elif response == "status":
                    self.print_paper_list()
                elif response == "help":
                    self.console.print(
                        "[cyan]命令: done (结束), status (状态), help (帮助)[/cyan]"
                    )
                else:
                    self.console.print(
                        "[yellow]未知命令。输入 'help' 查看帮助[/yellow]"
                    )

            # 最终状态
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
    )

    helper.load_papers()
    helper.print_paper_list()

    # 确认开始
    response = input("\n[yellow]是否开始下载？(y/n): [/yellow]")
    if response.lower() != "y":
        print("已取消")
        return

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

    args = parser.parse_args()

    # 运行异步主函数
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
