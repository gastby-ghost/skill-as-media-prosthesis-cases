#!/usr/bin/env python3
"""Generate an interactive HTML downloader page from merged-papers.yaml."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import urllib.parse
from pathlib import Path
from typing import Any

import yaml


def load_papers(path: Path) -> list[dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or []

    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict) and isinstance(data.get("papers"), list):
        return [item for item in data["papers"] if isinstance(item, dict)]
    return []


def get_field(entry: dict[str, Any], key: str, default: str = "") -> str:
    detail = entry.get("detail", {}) if isinstance(entry.get("detail"), dict) else {}
    value = entry.get(key)
    if value in (None, ""):
        value = detail.get(key, default)
    return str(value or default)


def build_pdf_url(url: str) -> str:
    if not url:
        return ""
    if "semanticscholar.org/paper/" in url and "format=pdf" not in url:
        return url + ("&format=pdf" if "?" in url else "?format=pdf")
    return url


def truncate(text: str, limit: int = 200) -> str:
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def _has_cjk(text: str) -> bool:
    """检测文本是否包含 CJK 字符（用于判断英文/中文论文）。"""
    for ch in text:
        cp = ord(ch)
        if (
            0x4E00 <= cp <= 0x9FFF  # CJK Unified Ideographs
            or 0x3400 <= cp <= 0x4DBF  # CJK Extension A
            or 0x20000 <= cp <= 0x2A6DF  # CJK Extension B
        ):
            return True
    return False


def build_google_scholar_search_url(title: str) -> str:
    """构建 Google Scholar 搜索链接。"""
    encoded = urllib.parse.quote(title)
    return f"https://scholar.google.com/scholar?q={encoded}"


def build_bing_academic_search_url(title: str) -> str:
    """构建 Bing 学术搜索链接。"""
    encoded = urllib.parse.quote(title)
    return f"https://www.bing.com/academic/search?q={encoded}"


def paper_uid(title: str, url: str) -> str:
    """生成论文唯一标识符：基于标题和URL的短哈希。"""
    content = f"{title}|{url}"
    return hashlib.md5(content.encode("utf-8")).hexdigest()[:12]


def _normalize_title_for_match(title: str) -> str:
    """规范化标题用于匹配（与 merge_search_results 保持一致）"""
    title = (title or "").strip().lower()
    title = re.sub(r"[^\w\s]", "", title, flags=re.UNICODE)
    return " ".join(title.split())


def _extract_doi_from_md(content: str) -> str | None:
    """从 metadata.md 内容中提取 DOI"""
    m = re.search(r"\*\*DOI\*\*:\s*(.+)$", content, re.MULTILINE)
    if m:
        doi = m.group(1).strip()
        if doi and doi.lower() not in ("", "无", "none", "n/a"):
            return doi.lower()
    return None


def build_materials_status(materials_dir: Path) -> dict[str, dict[str, Any]]:
    """扫描 materials/ 目录，构建 标题+DOI → 状态映射。

    Returns:
        {normalized_title: {bibkey, materials_path, has_content, has_pdf, has_metadata}}
        同时包含 {doi:xxx} 键用于 DOI 回退匹配。
    """
    status_map: dict[str, dict[str, Any]] = {}
    if not materials_dir.exists():
        return status_map

    for md_path in sorted(materials_dir.glob("*/metadata.md")):
        bibkey = md_path.parent.name
        paper_dir = md_path.parent

        try:
            content = md_path.read_text(encoding="utf-8")
        except Exception:
            continue

        m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if not m:
            continue
        title = m.group(1).strip()
        normalized = _normalize_title_for_match(title)
        if not normalized:
            continue

        status_entry = {
            "bibkey": bibkey,
            "materials_path": str(paper_dir.relative_to(materials_dir.parent)),
            "has_content": (paper_dir / "content.md").exists(),
            "has_pdf": any(paper_dir.glob("*.pdf")),
            "has_metadata": True,
        }

        # 标题索引
        if normalized not in status_map:
            status_map[normalized] = status_entry

        # DOI 索引（用于回退匹配）
        doi = _extract_doi_from_md(content)
        if doi:
            doi_key = f"doi:{doi}"
            if doi_key not in status_map:
                status_map[doi_key] = status_entry

    return status_map


def normalize_papers(
    entries: list[dict[str, Any]],
    materials_status: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    papers: list[dict[str, Any]] = []
    for index, entry in enumerate(entries, start=1):
        title = get_field(entry, "title", "未命名论文")
        journal = get_field(entry, "journal", "未知期刊")
        grade = get_field(entry, "grade", "未评估")
        url = get_field(entry, "url")
        year = get_field(entry, "year")
        abstract = get_field(entry, "abstract")
        uid = entry.get("_uid") or paper_uid(title, url)

        # 从 YAML 读取 lifecycle 状态
        lifecycle = entry.get("lifecycle") or {}
        initialized = bool(lifecycle.get("initialized", False))
        materials_path = lifecycle.get("materials_path", "")

        # 检测 materials 处理状态（标题优先，DOI 回退）
        mat_status = None
        if materials_status:
            normalized = _normalize_title_for_match(title)
            mat_status = materials_status.get(normalized)
            # DOI 回退匹配：标题未命中时用 DOI
            if mat_status is None:
                doi = (entry.get("doi") or "").strip().lower()
                if not doi:
                    # 从 detail 获取 DOI
                    detail = entry.get("detail", {}) if isinstance(entry.get("detail"), dict) else {}
                    doi = (detail.get("doi") or "").strip().lower()
                if doi:
                    mat_status = materials_status.get(f"doi:{doi}")

        papers.append(
            {
                "index": index,
                "uid": uid,
                "title": title,
                "journal": journal,
                "grade": grade or "未评估",
                "url": url,
                "pdf_url": build_pdf_url(url),
                "year": year,
                "abstract": truncate(abstract, 220),
                "initialized": initialized,
                "materials_path": materials_path,
                "mat_has_content": mat_status.get("has_content", False) if mat_status else False,
                "mat_has_pdf": mat_status.get("has_pdf", False) if mat_status else False,
                "mat_bibkey": mat_status.get("bibkey", "") if mat_status else "",
                "mat_relpath": mat_status.get("materials_path", "") if mat_status else "",
            }
        )
    return papers


def storage_key(input_path: Path, papers: list[dict[str, Any]]) -> str:
    digest = hashlib.md5(str(input_path.resolve()).encode("utf-8")).hexdigest()[:8]
    stem = input_path.stem.replace("-", "_")
    # 加入论文集的指纹，确保每次内容变更后 localStorage 不残留旧状态
    content_hash = hashlib.md5(
        "|".join(p["uid"] for p in papers[:100]).encode("utf-8")
    ).hexdigest()[:6]
    return f"pp_{digest}_{content_hash}"


def render_rows(papers: list[dict[str, Any]]) -> str:
    rows: list[str] = []
    for paper in papers:
        title = html.escape(paper["title"])
        abstract = html.escape(paper["abstract"])
        journal = html.escape(paper["journal"])
        year = html.escape(paper["year"] or "")
        grade = html.escape(paper["grade"])
        uid = paper["uid"]

        # materials 处理状态
        mat_code = ""
        mat_status_html = ""
        if paper.get("mat_has_content"):
            mat_code = "processed"
            relpath = html.escape(paper.get("mat_relpath", ""))
            bibkey = html.escape(paper.get("mat_bibkey", ""))
            mat_status_html = (
                f'<a href="../materials/{bibkey}/content.md" class="mat-badge mat-processed" '
                f'title="{relpath}">已整理</a>'
            )
        elif paper.get("mat_has_pdf"):
            mat_code = "pdf-only"
            bibkey = html.escape(paper.get("mat_bibkey", ""))
            mat_status_html = (
                f'<a href="../materials/{bibkey}/" class="mat-badge mat-pdf-only" '
                f'title="仅有 PDF">仅PDF</a>'
            )
        elif paper.get("initialized"):
            mat_code = "initialized"
            mat_status_html = '<span class="mat-badge mat-initialized">已入库</span>'
        else:
            mat_code = "missing"
            mat_status_html = '<span class="mat-badge mat-missing">未入库</span>'

        row = [
            f'<tr data-grade="{grade}" data-mat="{mat_code}" data-uid="{uid}" id="row-{uid}" class="row-mat-{mat_code}">',
            f"<td>{paper['index']}</td>",
            '<td class="title-cell">',
            f'<span class="title">{title}</span>',
        ]
        if abstract:
            row.append(f'<p class="abstract">{abstract}</p>')
        row.extend([
            "</td>",
            f'<td class="journal-cell">{journal}</td>',
            f"<td>{year}</td>",
            f'<td><span class="grade-badge grade-{grade}">{grade}</span></td>',
            f'<td class="mat-status-cell">{mat_status_html}</td>',
            '<td class="status-cell">',
        ])

        if paper["pdf_url"]:
            href = html.escape(paper["pdf_url"], quote=True)
            row.append(
                f'<a href="{href}" target="_blank" rel="noopener noreferrer" '
                f'class="download-link" id="link-{uid}" '
                f'onclick="markAsClicked(\'{uid}\')">📥 下载</a>'
            )
        else:
            row.append('<span class="download-link disabled">无链接</span>')

        # 英文论文：添加 Google Scholar + Bing 学术检索按钮
        if not _has_cjk(title):
            scholar_url = html.escape(build_google_scholar_search_url(paper["title"]), quote=True)
            bing_url = html.escape(build_bing_academic_search_url(paper["title"]), quote=True)
            row.append(
                '<div class="search-btns">'
                f'<a href="{scholar_url}" target="_blank" rel="noopener noreferrer" '
                f'class="search-btn scholar-btn" title="Google Scholar 检索">Scholar</a>'
                f'<a href="{bing_url}" target="_blank" rel="noopener noreferrer" '
                f'class="search-btn bing-btn" title="Bing 学术检索">Bing学术</a>'
                '</div>'
            )

        row.extend(["</td>", "</tr>"])
        rows.append("\n".join(row))

    return "\n\n".join(rows)


def build_html(input_path: Path, papers: list[dict[str, Any]]) -> str:
    total = len(papers)
    initialized_count = sum(1 for p in papers if p.get("initialized"))
    # 用唯一 bibkey 计数（而非 YAML 条目），避免同一论文多条记录重复计数
    unique_processed = len(set(p.get("mat_bibkey") for p in papers if p.get("mat_has_content") and p.get("mat_bibkey")))
    pct = round(initialized_count / total * 100) if total > 0 else 0
    json_payload = json.dumps(papers, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(input_path.stem)
    storage = storage_key(input_path, papers)
    rows = render_rows(papers)

    return f"""<!DOCTYPE html>
<html lang=\"zh-CN\">
<head>
    <meta charset=\"UTF-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
    <title>论文下载助手 - {title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
            padding: 30px;
        }}
        .header {{ text-align: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 3px solid #667eea; }}
        .header h1 {{ color: #333; font-size: 32px; margin-bottom: 10px; }}
        .header p {{ color: #666; font-size: 14px; }}
        .stats {{ display: flex; justify-content: center; gap: 30px; margin: 20px 0; flex-wrap: wrap; }}
        .stat-box {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; padding: 15px 25px; border-radius: 8px; text-align: center; min-width: 150px;
        }}
        .stat-box .number {{ font-size: 28px; font-weight: bold; display: block; }}
        .stat-box .label {{ font-size: 14px; opacity: 0.9; }}
        .controls {{ display: flex; gap: 15px; margin-bottom: 20px; flex-wrap: wrap; align-items: center; }}
        .filter-group {{ display: flex; align-items: center; gap: 10px; }}
        .filter-group label {{ font-weight: 600; color: #555; }}
        .filter-group select {{ padding: 8px 15px; border: 2px solid #ddd; border-radius: 6px; font-size: 14px; cursor: pointer; }}
        button {{ padding: 10px 20px; border: none; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.2s; }}
        .btn-reset {{ background: #ff6b6b; color: white; }}
        .btn-export {{ background: #51cf66; color: white; }}
        .btn-mark-all {{ background: #4dabf7; color: white; }}
        button:hover {{ transform: translateY(-1px); filter: brightness(0.98); }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        thead {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }}
        th {{ padding: 15px; text-align: left; font-weight: 600; font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px; }}
        td {{ padding: 15px; border-bottom: 1px solid #eee; vertical-align: top; }}
        tbody tr:hover {{ filter: brightness(0.96); }}
        tbody tr.hidden {{ display: none; }}
        .row-mat-processed {{ background-color: #f0fff4; }}
        .row-mat-pdf-only {{ background-color: #fff8f0; }}
        .row-mat-initialized {{ background-color: #f0f4ff; }}
        .row-mat-missing {{ background-color: #fff0f0; }}
        .grade-badge {{ display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; text-transform: uppercase; }}
        .grade-P0 {{ background: #ff6b6b; color: white; }}
        .grade-P1 {{ background: #ffa94d; color: white; }}
        .grade-P2 {{ background: #ffd43b; color: #333; }}
        .grade-P3 {{ background: #a9e34b; color: #333; }}
        .grade-未评估, .grade-N/A {{ background: #e9ecef; color: #666; }}
        .download-link {{ display: inline-block; padding: 8px 16px; background: #667eea; color: white; text-decoration: none; border-radius: 6px; font-size: 14px; font-weight: 600; }}
        .download-link.downloaded {{ background: #51cf66; }}
        .download-link.disabled {{ background: #adb5bd; cursor: not-allowed; }}
        .search-btns {{ margin-top: 6px; display: flex; gap: 4px; flex-wrap: wrap; }}
        .search-btn {{
            display: inline-block; padding: 4px 8px; color: white; text-decoration: none;
            border-radius: 4px; font-size: 11px; font-weight: 600; transition: all 0.2s;
        }}
        .search-btn:hover {{ filter: brightness(0.9); }}
        .scholar-btn {{ background: #4285f4; }}
        .bing-btn {{ background: #00897b; }}
        .initialized-badge {{ display: inline-block; padding: 4px 10px; background: #339af0; color: white; border-radius: 12px; font-size: 11px; font-weight: 600; margin-left: 6px; white-space: nowrap; }}
        .title-cell {{ max-width: 480px; }}
        .title {{ font-weight: 600; color: #333; margin-bottom: 5px; display: block; }}
        .abstract {{ font-size: 12px; color: #666; line-height: 1.5; }}
        .journal-cell {{ max-width: 220px; font-size: 14px; color: #555; }}
        .status-cell {{ text-align: center; }}
        .mat-status-cell {{ text-align: center; }}
        .mat-badge {{ display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; white-space: nowrap; text-decoration: none; }}
        .mat-processed {{ background: #51cf66; color: white; }}
        .mat-pdf-only {{ background: #ffa94d; color: white; }}
        .mat-initialized {{ background: #339af0; color: white; }}
        .mat-missing {{ background: #ff6b6b; color: white; }}
        .mat-badge.mat-processed:hover {{ filter: brightness(0.9); }}
        .mat-badge.mat-pdf-only:hover {{ filter: brightness(0.9); }}
        .mat-badge.mat-missing:hover {{ filter: brightness(0.9); }}
        @media (max-width: 900px) {{
            body {{ padding: 10px; }}
            .container {{ padding: 16px; }}
            table, thead, tbody, th, td, tr {{ display: block; }}
            thead {{ display: none; }}
            tr {{ margin-bottom: 15px; border: 1px solid #eee; border-radius: 8px; overflow: hidden; }}
            td {{ border-bottom: none; padding: 10px 12px; }}
            .title-cell, .journal-cell {{ max-width: none; }}
        }}
    </style>
</head>
<body>
    <div class=\"container\">
        <div class=\"header\">
            <h1>📚 论文下载助手</h1>
            <p>{html.escape(str(input_path))}</p>
        </div>

        <div class=\"stats\">
            <div class=\"stat-box\"><span class=\"number\">{total}</span><span class=\"label\">总论文数</span></div>
            <div class=\"stat-box\" style=\"background: linear-gradient(135deg, #339af0 0%, #1c7ed6 100%)\"><span class=\"number\">{initialized_count}</span><span class=\"label\">已入库</span></div>
            <div class=\"stat-box\" style=\"background: linear-gradient(135deg, #ff6b6b 0%, #e03131 100%)\"><span class=\"number\">{total - initialized_count}</span><span class=\"label\">待入库</span></div>
            <div class=\"stat-box\" style=\"background: linear-gradient(135deg, #51cf66 0%, #2b8a3e 100%)\"><span class=\"number\">{unique_processed}</span><span class=\"label\">已整理</span></div>
        </div>

        <div class=\"controls\">
            <div class=\"filter-group\">
                <label for=\"grade-filter\">等级:</label>
                <select id=\"grade-filter\" onchange=\"filterTable()\">
                    <option value=\"全部\">全部</option>
                    <option value=\"P0\">P0</option>
                    <option value=\"P1\">P1</option>
                    <option value=\"P2\">P2</option>
                    <option value=\"P3\">P3</option>
                    <option value=\"未评估\">未评估</option>
                </select>
            </div>
            <div class=\"filter-group\">
                <label for=\"mat-filter\">入库状态:</label>
                <select id=\"mat-filter\" onchange=\"filterTable()\">
                    <option value=\"全部\">全部</option>
                    <option value=\"processed\">已整理</option>
                    <option value=\"pdf-only\">仅PDF</option>
                    <option value=\"initialized\">已入库</option>
                    <option value=\"missing\">未入库</option>
                </select>
            </div>
            <div class=\"filter-group\">
                <label for=\"click-filter\">点击:</label>
                <select id=\"click-filter\" onchange=\"filterTable()\">
                    <option value=\"全部\">全部</option>
                    <option value=\"clicked\">已点击</option>
                    <option value=\"unclicked\">未点击</option>
                </select>
            </div>
            <button class=\"btn-reset\" onclick=\"resetAll()\">🔄 重置点击</button>
            <button class=\"btn-mark-all\" onclick=\"markAllAsClicked()\">✅ 全部已点击</button>
            <button class=\"btn-export\" onclick=\"exportClickedList()\">📥 导出已点击</button>
        </div>

        <table id=\"papers-table\">
            <thead>
                <tr>
                    <th width=\"4%\">序号</th>
                    <th width=\"38%\">标题</th>
                    <th width=\"13%\">期刊</th>
                    <th width=\"8%\">年份</th>
                    <th width=\"8%\">等级</th>
                    <th width=\"10%\">Materials</th>
                    <th width=\"19%\">操作</th>
                </tr>
            </thead>
            <tbody id=\"papers-body\">
{rows}
            </tbody>
        </table>
    </div>

    <script>
        const STORAGE_KEY = {json.dumps(storage, ensure_ascii=False)};
        const papers = {json_payload};

        function getClickedPapers() {{
            const clicked = localStorage.getItem(STORAGE_KEY);
            return clicked ? JSON.parse(clicked) : [];
        }}

        function saveClickedPapers(papersList) {{
            localStorage.setItem(STORAGE_KEY, JSON.stringify(papersList));
        }}

        function markAsClicked(uid) {{
            const clicked = getClickedPapers();
            if (!clicked.includes(uid)) {{
                clicked.push(uid);
                saveClickedPapers(clicked);
                updateUI();
            }}
        }}

        function updateUI() {{
            const clicked = getClickedPapers();
            papers.forEach((paper) => {{
                const link = document.getElementById(`link-${{paper.uid}}`);
                const row = document.getElementById(`row-${{paper.uid}}`);
                if (!link || !row) return;
                if (clicked.includes(paper.uid)) {{
                    link.classList.add('downloaded');
                    link.textContent = '✅ 已点击';
                }} else {{
                    link.classList.remove('downloaded');
                    link.textContent = '📥 下载';
                }}
            }});
            updateFilterCounts();
            filterTable();
        }}

        function updateFilterCounts() {{
            const clicked = getClickedPapers();
            // 计算各维度的计数
            const gradeCounts = {{}};
            const matCounts = {{}};
            let clickedCount = 0;
            papers.forEach((p) => {{
                gradeCounts[p.grade] = (gradeCounts[p.grade] || 0) + 1;
                const row = document.getElementById(`row-${{p.uid}}`);
                const mat = row ? row.dataset.mat : 'missing';
                matCounts[mat] = (matCounts[mat] || 0) + 1;
                if (clicked.includes(p.uid)) clickedCount++;
            }});

            // 更新等级筛选选项数量
            ['P0', 'P1', 'P2', 'P3'].forEach((g) => {{
                const opt = document.querySelector(`#grade-filter option[value="${{g}}"]`);
                if (opt) opt.textContent = `${{g}} (${{gradeCounts[g] || 0}})`;
            }});
            const ungradedOpt = document.querySelector('#grade-filter option[value="未评估"]');
            if (ungradedOpt) ungradedOpt.textContent = `未评估 (${{gradeCounts['未评估'] || 0}})`;

            // 更新入库状态筛选选项数量
            const matLabels = {{processed:'已整理','pdf-only':'仅PDF',initialized:'已入库',missing:'未入库'}};
            ['processed', 'pdf-only', 'initialized', 'missing'].forEach((m) => {{
                const opt = document.querySelector(`#mat-filter option[value="${{m}}"]`);
                if (opt) opt.textContent = `${{matLabels[m]}} (${{matCounts[m] || 0}})`;
            }});

            // 更新点击筛选选项数量
            const clickOpt1 = document.querySelector('#click-filter option[value="clicked"]');
            const clickOpt2 = document.querySelector('#click-filter option[value="unclicked"]');
            if (clickOpt1) clickOpt1.textContent = `已点击 (${{clickedCount}})`;
            if (clickOpt2) clickOpt2.textContent = `未点击 (${{papers.length - clickedCount}})`;
        }}

        function filterTable() {{
            const gradeVal = document.getElementById('grade-filter').value;
            const matVal = document.getElementById('mat-filter').value;
            const clickVal = document.getElementById('click-filter').value;
            const clicked = getClickedPapers();

            document.querySelectorAll('#papers-body tr').forEach((row) => {{
                const gradeOk = gradeVal === '全部' || row.dataset.grade === gradeVal;
                const matOk = matVal === '全部' || row.dataset.mat === matVal;
                const isClicked = clicked.includes(row.dataset.uid);
                const clickOk = clickVal === '全部' || (clickVal === 'clicked' && isClicked) || (clickVal === 'unclicked' && !isClicked);

                if (gradeOk && matOk && clickOk) {{
                    row.classList.remove('hidden');
                }} else {{
                    row.classList.add('hidden');
                }}
            }});
        }}

        function resetAll() {{
            localStorage.removeItem(STORAGE_KEY);
            updateUI();
        }}

        function markAllAsClicked() {{
            saveClickedPapers(papers.map((paper) => paper.uid));
            updateUI();
        }}

        function exportClickedList() {{
            const clicked = getClickedPapers();
            const clickedPapers = papers.filter((paper) => clicked.includes(paper.uid));
            let content = '已点击论文列表\\n';
            content += '='.repeat(81) + '\\n\\n';
            content += `总计: ${{clickedPapers.length}} 篇论文\\n\\n`;
            clickedPapers.forEach((paper) => {{
                content += `${{paper.index}}. ${{paper.title}}\\n`;
                content += `   期刊: ${{paper.journal}}\\n`;
                content += `   年份: ${{paper.year}}\\n`;
                content += `   等级: ${{paper.grade}}\\n`;
                content += `   链接: ${{paper.url}}\\n\\n`;
            }});
            const blob = new Blob([content], {{ type: 'text/plain;charset=utf-8' }});
            const blobUrl = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = blobUrl;
            a.download = 'clicked_papers.txt';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(blobUrl);
        }}

        // 默认聚焦未入库论文（最需要处理的），可通过筛选器切换
        document.getElementById('mat-filter').value = 'missing';
        updateUI();
    </script>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="从 merged-papers.yaml 生成下载 HTML 页面")
    parser.add_argument("-i", "--input", required=True, help="输入 YAML 文件路径")
    parser.add_argument("-o", "--output", help="输出 HTML 文件路径，默认与输入同目录同名加 -download.html")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve() if args.output else input_path.with_name(f"{input_path.stem}-download.html")

    if not input_path.exists():
        print(f"错误: 输入文件不存在: {input_path}")
        return 1

    # 尝试定位 materials/ 目录（input 在 planning/merged-papers.yaml 时）
    materials_dir = input_path.parent.parent / "materials"

    papers = normalize_papers(
        load_papers(input_path),
        materials_status=build_materials_status(materials_dir),
    )
    html_content = build_html(input_path, papers)
    output_path.write_text(html_content, encoding="utf-8")

    unique_processed = len(set(p.get("mat_bibkey") for p in papers if p.get("mat_has_content") and p.get("mat_bibkey")))
    print(f"输入文件: {input_path}")
    print(f"输出文件: {output_path}")
    print(f"总论文数: {len(papers)}")
    print(f"已整理(唯一): {unique_processed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
