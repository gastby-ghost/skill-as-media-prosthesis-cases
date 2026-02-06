#!/usr/bin/env python3
"""
论文下载助手

生成包含所有论文下载链接的 HTML 文件，用户可在浏览器中直接下载并跟踪下载状态。

功能：
1. 从筛选后的 YAML 文件读取论文列表
2. 生成 HTML 文件，包含所有论文信息和下载链接
3. 点击下载链接后自动标记为已下载（变色）
4. 使用 localStorage 持久化存储下载状态
5. 支持按等级筛选、重置状态、导出已下载列表
"""

import hashlib
import json
import sys
from pathlib import Path
from typing import Dict, List
from urllib.parse import urlparse

import yaml
from jinja2 import Template
from rich.console import Console
from rich.panel import Panel
from rich.table import Table


class PaperDownloadHelper:
    """论文下载助手"""

    def __init__(self, input_file: Path, output_file: Path = None):
        self.input_file = Path(input_file)
        self.output_file = output_file or self.input_file.parent / f"{self.input_file.stem}-download.html"
        self.console = Console()
        self.papers: List[Dict] = []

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
            # 将 None 转换为 '未评估'
            if grade is None:
                grade = '未评估'
            grade_counts[grade] = grade_counts.get(grade, 0) + 1

        # 自定义排序：P0 > P1 > P2 > P3 > 未评估 > N/A
        grade_order = {'P0': 0, 'P1': 1, 'P2': 2, 'P3': 3, '未评估': 4, 'N/A': 5}
        grade_info = ', '.join([
            f"{k}: {v}" for k, v in sorted(
                grade_counts.items(),
                key=lambda x: (grade_order.get(x[0], 99), x[0])
            )
        ])

        self.console.print(
            Panel(
                f"[green]论文数量:[/green] {len(self.papers)}\n"
                f"[green]等级分布:[/green] {grade_info}",
                title="[cyan]加载论文列表[/cyan]",
            )
        )

    def print_paper_list(self):
        """打印论文列表预览"""
        table = Table(title="论文列表预览")
        table.add_column("序号", style="cyan", width=4)
        table.add_column("标题", style="white")
        table.add_column("期刊", style="yellow")
        table.add_column("等级", style="green")

        # 只显示前 10 篇
        preview_papers = self.papers[:10]
        for i, paper in enumerate(preview_papers, 1):
            title = paper.get("title", "")
            journal = paper.get("journal") or ""
            table.add_row(
                str(i),
                title[:50] + "..." if len(title) > 50 else title,
                journal[:30],
                paper.get("grade", "N/A"),
            )

        if len(self.papers) > 10:
            table.add_row("...", f"(还有 {len(self.papers) - 10} 篇)", "", "")

        self.console.print(table)

    def extract_pdf_url(self, paper: Dict) -> str:
        """提取 PDF 下载链接"""
        # 优先使用 detail 中的 url
        url = paper.get("url") or paper.get("detail", {}).get("url", "")

        # 如果是 Semantic Scholar 链接，尝试构建 PDF 链接
        if "semanticscholar.org" in url:
            paper_id = url.split("/")[-1]
            # Semantic Scholar 的 PDF 链接格式
            pdf_url = f"https://www.semanticscholar.org/paper/{paper_id}"

            # 尝试添加 PDF 参数
            if "?" not in pdf_url:
                pdf_url += "?format=pdf"

            return pdf_url

        return url

    def get_unique_storage_suffix(self) -> str:
        """
        生成唯一的 localStorage key 后缀

        使用完整路径的哈希值确保不同选题的 HTML 文件不会冲突

        Returns:
            str: 唯一的后缀字符串（8位哈希 + 文件名）
        """
        # 获取输入文件的绝对路径
        abs_path = str(self.input_file.resolve())

        # 生成路径的哈希值（前8位）
        path_hash = hashlib.md5(abs_path.encode('utf-8')).hexdigest()[:8]

        # 获取文件名（不含扩展名）
        file_name = self.input_file.stem.replace('-', '_')

        # 组合：路径哈希 + 文件名
        # 例如: a1b2c3d4_merged_papers
        unique_suffix = f"{path_hash}_{file_name}"

        return unique_suffix

    def generate_html(self):
        """生成 HTML 文件（统一格式）"""
        # 准备论文数据
        papers_data = []
        for i, paper in enumerate(self.papers, 1):
            title = paper.get("title", "无标题")
            journal = paper.get("journal") or "未知期刊"
            grade = paper.get("grade") or "未评估"
            url = paper.get("url") or paper.get("detail", {}).get("url", "")

            # 统一格式：year 在顶层
            year = paper.get("year") or paper.get("detail", {}).get("year", "")

            # abstract 在 detail 内
            detail = paper.get("detail", {})
            abstract = detail.get("abstract", "")[:200]

            # 提取 PDF 链接
            pdf_url = self.extract_pdf_url(paper)

            papers_data.append({
                "index": i,
                "title": title,
                "journal": journal,
                "grade": grade,
                "url": url,
                "pdf_url": pdf_url,
                "year": year,
                "abstract": abstract,
            })

        # HTML 模板
        html_template = Template("""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>论文下载助手 - {{ title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
            padding: 30px;
        }

        .header {
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 3px solid #667eea;
        }

        .header h1 {
            color: #333;
            font-size: 32px;
            margin-bottom: 10px;
        }

        .stats {
            display: flex;
            justify-content: center;
            gap: 30px;
            margin: 20px 0;
            flex-wrap: wrap;
        }

        .stat-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 25px;
            border-radius: 8px;
            text-align: center;
            min-width: 150px;
        }

        .stat-box .number {
            font-size: 28px;
            font-weight: bold;
            display: block;
        }

        .stat-box .label {
            font-size: 14px;
            opacity: 0.9;
        }

        .controls {
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
            flex-wrap: wrap;
            align-items: center;
        }

        .filter-group {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .filter-group label {
            font-weight: 600;
            color: #555;
        }

        .filter-group select {
            padding: 8px 15px;
            border: 2px solid #ddd;
            border-radius: 6px;
            font-size: 14px;
            cursor: pointer;
            transition: border-color 0.3s;
        }

        .filter-group select:hover {
            border-color: #667eea;
        }

        button {
            padding: 10px 20px;
            border: none;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }

        .btn-reset {
            background: #ff6b6b;
            color: white;
        }

        .btn-reset:hover {
            background: #ee5a5a;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(238, 90, 90, 0.3);
        }

        .btn-export {
            background: #51cf66;
            color: white;
        }

        .btn-export:hover {
            background: #40c057;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(64, 192, 87, 0.3);
        }

        .btn-mark-all {
            background: #4dabf7;
            color: white;
        }

        .btn-mark-all:hover {
            background: #339af0;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(51, 154, 240, 0.3);
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        thead {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        th {
            padding: 15px;
            text-align: left;
            font-weight: 600;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        td {
            padding: 15px;
            border-bottom: 1px solid #eee;
        }

        tbody tr {
            transition: background-color 0.2s;
        }

        tbody tr:hover {
            background-color: #f8f9fa;
        }

        tbody tr.downloaded {
            background-color: #d4edda;
        }

        tbody tr.downloaded:hover {
            background-color: #c3e6cb;
        }

        .grade-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }

        .grade-P0 { background: #ff6b6b; color: white; }
        .grade-P1 { background: #ffa94d; color: white; }
        .grade-P2 { background: #ffd43b; color: #333; }
        .grade-P3 { background: #a9e34b; color: #333; }
        .grade-未评估 { background: #e9ecef; color: #666; }
        .grade-N/A { background: #e9ecef; color: #666; }

        .download-link {
            display: inline-block;
            padding: 8px 16px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 600;
            transition: all 0.3s;
        }

        .download-link:hover {
            background: #5568d3;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }

        .download-link.downloaded {
            background: #51cf66;
            cursor: default;
        }

        .download-link.downloaded:hover {
            background: #51cf66;
            transform: none;
            box-shadow: none;
        }

        .title-cell {
            max-width: 400px;
        }

        .title {
            font-weight: 600;
            color: #333;
            margin-bottom: 5px;
            display: block;
        }

        .abstract {
            font-size: 12px;
            color: #666;
            line-height: 1.4;
        }

        .journal-cell {
            max-width: 200px;
            font-size: 14px;
            color: #555;
        }

        .status-cell {
            text-align: center;
        }

        .status-icon {
            font-size: 20px;
        }

        .hidden {
            display: none;
        }

        @media (max-width: 1024px) {
            .container {
                padding: 15px;
            }

            table {
                font-size: 12px;
            }

            th, td {
                padding: 10px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 论文下载助手</h1>
            <p style="color: #666; margin-top: 10px;">点击下载链接后，链接会自动标记为已下载（绿色）</p>
        </div>

        <div class="stats">
            <div class="stat-box">
                <span class="number" id="total-count">{{ total_papers }}</span>
                <span class="label">总论文数</span>
            </div>
            <div class="stat-box">
                <span class="number" id="downloaded-count">0</span>
                <span class="label">已下载</span>
            </div>
            <div class="stat-box">
                <span class="number" id="progress-percent">0%</span>
                <span class="label">进度</span>
            </div>
        </div>

        <div class="controls">
            <div class="filter-group">
                <label for="grade-filter">筛选等级:</label>
                <select id="grade-filter" onchange="filterPapers()">
                    <option value="all">全部</option>
                    <option value="P0">P0</option>
                    <option value="P1">P1</option>
                    <option value="P2">P2</option>
                    <option value="P3">P3</option>
                    <option value="未评估">未评估</option>
                </select>
            </div>

            <button class="btn-reset" onclick="resetAll()">🔄 重置所有状态</button>
            <button class="btn-mark-all" onclick="markAllAsDownloaded()">✅ 标记全部已下载</button>
            <button class="btn-export" onclick="exportDownloadedList()">📥 导出已下载列表</button>
        </div>

        <table id="papers-table">
            <thead>
                <tr>
                    <th width="5%">序号</th>
                    <th width="45%">标题</th>
                    <th width="15%">期刊</th>
                    <th width="10%">年份</th>
                    <th width="10%">等级</th>
                    <th width="15%">操作</th>
                </tr>
            </thead>
            <tbody id="papers-body">
                {% for paper in papers %}
                <tr data-grade="{{ paper.grade }}" data-index="{{ paper.index }}" id="row-{{ paper.index }}">
                    <td>{{ paper.index }}</td>
                    <td class="title-cell">
                        <span class="title">{{ paper.title }}</span>
                        {% if paper.abstract %}
                        <p class="abstract">{{ paper.abstract }}...</p>
                        {% endif %}
                    </td>
                    <td class="journal-cell">{{ paper.journal }}</td>
                    <td>{{ paper.year }}</td>
                    <td><span class="grade-badge grade-{{ paper.grade }}">{{ paper.grade }}</span></td>
                    <td class="status-cell">
                        <a href="{{ paper.pdf_url }}"
                           target="_blank"
                           rel="noopener noreferrer"
                           class="download-link"
                           id="link-{{ paper.index }}"
                           onclick="markAsDownloaded({{ paper.index }})">
                           📥 下载
                        </a>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>

    <script>
        // 从 localStorage 加载已下载的论文列表
        const STORAGE_KEY = 'downloaded_papers_{{ storage_suffix }}';

        function getDownloadedPapers() {
            const downloaded = localStorage.getItem(STORAGE_KEY);
            return downloaded ? JSON.parse(downloaded) : [];
        }

        function saveDownloadedPapers(papers) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(papers));
        }

        function markAsDownloaded(index) {
            const downloaded = getDownloadedPapers();
            if (!downloaded.includes(index)) {
                downloaded.push(index);
                saveDownloadedPapers(downloaded);
                updateUI();
            }
        }

        function updateUI() {
            const downloaded = getDownloadedPapers();
            const total = {{ total_papers }};
            const downloadedCount = downloaded.length;
            const progress = total > 0 ? Math.round((downloadedCount / total) * 100) : 0;

            // 更新统计
            document.getElementById('downloaded-count').textContent = downloadedCount;
            document.getElementById('progress-percent').textContent = progress + '%';

            // 更新链接状态
            downloaded.forEach(index => {
                const link = document.getElementById(`link-${index}`);
                const row = document.getElementById(`row-${index}`);

                if (link) {
                    link.classList.add('downloaded');
                    link.innerHTML = '✅ 已下载';
                }

                if (row) {
                    row.classList.add('downloaded');
                }
            });
        }

        function resetAll() {
            if (confirm('确定要重置所有下载状态吗？')) {
                localStorage.removeItem(STORAGE_KEY);
                location.reload();
            }
        }

        function markAllAsDownloaded() {
            if (confirm('确定要将所有论文标记为已下载吗？')) {
                const total = {{ total_papers }};
                const allIndexes = Array.from({length: total}, (_, i) => i + 1);
                saveDownloadedPapers(allIndexes);
                updateUI();
            }
        }

        function filterPapers() {
            const filter = document.getElementById('grade-filter').value;
            const rows = document.querySelectorAll('#papers-body tr');

            rows.forEach(row => {
                if (filter === 'all' || row.dataset.grade === filter) {
                    row.classList.remove('hidden');
                } else {
                    row.classList.add('hidden');
                }
            });
        }

        function exportDownloadedList() {
            const downloaded = getDownloadedPapers();
            const papers = {{ papers_json | safe }};

            const downloadedPapers = papers.filter(p => downloaded.includes(p.index));

            let content = '已下载论文列表\\n';
            content += '=' + '='.repeat(80) + '\\n\\n';
            content += `总计: ${downloadedPapers.length} 篇论文\\n\\n`;

            downloadedPapers.forEach(paper => {
                content += `${paper.index}. ${paper.title}\\n`;
                content += `   期刊: ${paper.journal}\\n`;
                content += `   年份: ${paper.year}\\n`;
                content += `   等级: ${paper.grade}\\n`;
                content += `   链接: ${paper.url}\\n\\n`;
            });

            const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'downloaded_papers.txt';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }

        // 页面加载时初始化
        document.addEventListener('DOMContentLoaded', updateUI);
    </script>
</body>
</html>
        """)

        # 生成 HTML
        html_content = html_template.render(
            title=self.input_file.stem,
            total_papers=len(self.papers),
            storage_suffix=self.get_unique_storage_suffix(),
            papers=papers_data,
            papers_json=json.dumps(papers_data, ensure_ascii=False),
        )

        # 保存 HTML 文件
        with open(self.output_file, "w", encoding="utf-8") as f:
            f.write(html_content)

        self.console.print(
            f"[green]✓ HTML 文件已生成: {self.output_file}[/green]"
        )
        self.console.print(
            f"[cyan]提示: 在浏览器中打开此文件即可开始下载论文[/cyan]"
        )

    def save_download_record(self):
        """保存下载记录（保留兼容性）"""
        record_file = self.input_file.parent / f"{self.input_file.stem}-downloaded.json"

        record = {
            "total_papers": len(self.papers),
            "html_file": str(self.output_file),
            "instructions": "在浏览器中打开生成的 HTML 文件进行下载",
        }

        with open(record_file, "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)

        self.console.print(
            f"[green]✓ 下载记录已保存到: {record_file}[/green]"
        )


def main():
    """主函数入口"""
    import argparse

    parser = argparse.ArgumentParser(
        description="论文下载助手 - 生成包含所有论文下载链接的 HTML 文件"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=str,
        required=True,
        help="筛选后的论文 YAML 文件路径",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="输出的 HTML 文件路径（默认：与输入文件同名，后缀为 -download.html）",
    )

    args = parser.parse_args()

    helper = PaperDownloadHelper(
        input_file=args.input,
        output_file=Path(args.output) if args.output else None,
    )

    helper.load_papers()
    helper.print_paper_list()
    helper.generate_html()
    helper.save_download_record()


if __name__ == "__main__":
    main()
