#!/usr/bin/env python3
"""Merge retained search results into planning/merged-papers.yaml."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from shared.lib.utils.yaml_utils import merge_lifecycle

import yaml

GRADE_ORDER = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}


def load_materials_index(planning_dir: Path) -> dict[str, str]:
    """加载 materials-index.json 中的 paper_keys 映射

    Returns:
        paper_key → bibkey 的字典，如 {"doi:10.xxx": "bibkey1", "title:normalized": "bibkey2"}
        文件不存在或解析失败时返回空字典。
    """
    index_path = planning_dir / "materials-index.json"
    if not index_path.exists():
        return {}

    try:
        with open(index_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("paper_keys", {})
    except Exception:
        return {}


def load_yaml(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def dump_yaml(path: Path, data: Any) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, allow_unicode=True, sort_keys=False, width=120)


# ---------------------------------------------------------------------------
# Identity helpers — 委托给共享模块
# ---------------------------------------------------------------------------

from difflib import SequenceMatcher

from shared.lib.utils.paper_identity import (
    normalize_title,
    normalize_scalar,
    paper_key,
    load_rejected_papers,
)


def normalize_for_match(text: str) -> str:
    """标准化文本用于标题相似度比对：小写 + 标点替换空格 + 合并空白"""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def grade_rank(paper: dict[str, Any]) -> int:
    return GRADE_ORDER.get(str(paper.get("grade") or "").strip(), 99)


def content_score(value: Any) -> int:
    if isinstance(value, dict):
        return sum(content_score(v) for v in value.values())
    if isinstance(value, list):
        return sum(content_score(v) for v in value)
    return 1 if str(value or "").strip() else 0


def merge_missing(preferred: dict[str, Any], fallback: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(preferred)

    for key, fallback_value in fallback.items():
        preferred_value = result.get(key)

        # lifecycle 使用 "True wins" 合并策略
        if key == "lifecycle" and isinstance(fallback_value, dict):
            result["lifecycle"] = merge_lifecycle(
                result.get("lifecycle") or {}, fallback_value
            )
            continue

        if isinstance(preferred_value, dict) and isinstance(fallback_value, dict):
            result[key] = merge_missing(preferred_value, fallback_value)
            continue

        if isinstance(preferred_value, list) and isinstance(fallback_value, list):
            if not preferred_value and fallback_value:
                result[key] = copy.deepcopy(fallback_value)
            continue

        if preferred_value in (None, "", [], {}):
            result[key] = copy.deepcopy(fallback_value)

    return result


def choose_paper(existing: dict[str, Any], incoming: dict[str, Any]) -> dict[str, Any]:
    existing_rank = grade_rank(existing)
    incoming_rank = grade_rank(incoming)

    if incoming_rank < existing_rank:
        return merge_missing(incoming, existing)
    if existing_rank < incoming_rank:
        return merge_missing(existing, incoming)

    existing_score = content_score(existing)
    incoming_score = content_score(incoming)
    if incoming_score > existing_score:
        return merge_missing(incoming, existing)
    return merge_missing(existing, incoming)


def extract_papers(data: Any) -> list[dict[str, Any]]:
    if data is None:
        return []

    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]

    if isinstance(data, dict):
        if isinstance(data.get("papers"), list):
            return [item for item in data["papers"] if isinstance(item, dict)]
        if isinstance(data.get("articles"), list):
            return [item for item in data["articles"] if isinstance(item, dict)]
        if isinstance(data.get("search_expressions"), list):
            papers: list[dict[str, Any]] = []
            for expr in data["search_expressions"]:
                if not isinstance(expr, dict):
                    continue
                source = expr.get("source")
                for article in expr.get("articles", []) or []:
                    if not isinstance(article, dict):
                        continue
                    paper = copy.deepcopy(article)
                    if source and not paper.get("source"):
                        paper["source"] = source
                    papers.append(paper)
            return papers

    return []


def should_keep(paper: dict[str, Any], include_low_grade: bool) -> bool:
    grade = str(paper.get("grade") or "").strip()
    if include_low_grade:
        return True
    return grade in {"P0", "P1"}


def annotate_paper(paper: dict[str, Any], yaml_file: Path, iteration: int | None) -> dict[str, Any]:
    annotated = copy.deepcopy(paper)
    annotated.setdefault("source_file", yaml_file.name)
    if iteration is not None and annotated.get("iteration") in (None, ""):
        annotated["iteration"] = iteration
    # 注入 _uid 供 HTML 页面使用（与 paper_downloader.paper_uid 算法一致）
    if not annotated.get("_uid"):
        title = annotated.get("title", "")
        url = annotated.get("url", "")
        if title:
            content = f"{title}|{url}"
            annotated["_uid"] = hashlib.md5(content.encode("utf-8")).hexdigest()[:12]
    return annotated


def discover_result_files(planning_dir: Path) -> list[tuple[Path, int | None]]:
    result: list[tuple[Path, int | None]] = []

    foundational_dir = planning_dir / "temp" / "foundational"
    if foundational_dir.exists():
        for path in sorted(foundational_dir.glob("*.yaml")):
            result.append((path, None))

    for iter_dir in sorted((planning_dir / "temp").glob("iter-*"), key=lambda p: int(p.name.split("-")[-1])):
        try:
            iteration = int(iter_dir.name.split("-")[-1])
        except ValueError:
            iteration = None
        for path in sorted(iter_dir.glob("*.yaml")):
            result.append((path, iteration))

    return result


def build_targeted_yaml_files(planning_dir: Path) -> dict[int, set[str]]:
    """扫描所有 iter-N 的 search_tasks.json，返回 iteration → targeted YAML 文件名映射"""
    targeted: dict[int, set[str]] = {}
    temp_dir = planning_dir / "temp"
    if not temp_dir.exists():
        return targeted
    for iter_dir in sorted(temp_dir.glob("iter-*"), key=lambda p: int(p.name.split("-")[-1])):
        tasks_file = iter_dir / "search_tasks.json"
        if not tasks_file.exists():
            continue
        try:
            iteration = int(iter_dir.name.split("-")[-1])
        except ValueError:
            continue
        try:
            with open(tasks_file, "r", encoding="utf-8") as f:
                tasks_config = json.load(f)
            for task in tasks_config.get("tasks", []):
                if task.get("target_title"):
                    task_id = task["id"]
                    targeted.setdefault(iteration, set()).add(f"openalex_{task_id:02d}.yaml")
                    targeted.setdefault(iteration, set()).add(f"cnki_{task_id:02d}.yaml")
        except Exception:
            continue
    return targeted


def merge_results(planning_dir: Path, output_file: Path, include_existing: bool, include_low_grade: bool) -> dict[str, Any]:
    merged: list[dict[str, Any]] = []
    index_map: dict[str, int] = {}
    added = 0
    updated = 0
    scanned_files = 0
    scanned_papers = 0
    materials_dedup = 0
    rejected_skipped = 0

    # 加载 materials index 用于去重感知
    materials_keys = load_materials_index(planning_dir)

    # 加载黑名单用于过滤已拒绝论文
    rejected_keys = load_rejected_papers(planning_dir)

    # 加载定向检索任务对应的 YAML 文件（用于标记 reference_type）
    targeted_yaml_files = build_targeted_yaml_files(planning_dir)

    if include_existing and output_file.exists():
        existing_papers = extract_papers(load_yaml(output_file))
        for paper in existing_papers:
            # 补注 _uid（兼容改动前生成的 YAML）
            if not paper.get("_uid"):
                title = paper.get("title", "")
                url = paper.get("url", "")
                if title:
                    paper["_uid"] = hashlib.md5(f"{title}|{url}".encode("utf-8")).hexdigest()[:12]
            key = paper_key(paper)
            if not key:
                continue
            # 黑名单检查：跳过已被筛选流程移除的论文
            if key in rejected_keys:
                rejected_skipped += 1
                continue
            if key not in index_map:
                index_map[key] = len(merged)
                merged.append(paper)
            else:
                current_index = index_map[key]
                merged[current_index] = choose_paper(merged[current_index], paper)

    for yaml_file, iteration in discover_result_files(planning_dir):
        scanned_files += 1
        for paper in extract_papers(load_yaml(yaml_file)):
            if not should_keep(paper, include_low_grade):
                continue
            scanned_papers += 1
            paper = annotate_paper(paper, yaml_file, iteration)
            # 定向检索任务产出的论文标记为 citation 型（仅本 iteration 的 YAML）
            if iteration is not None and not paper.get("reference_type"):
                iter_targeted = targeted_yaml_files.get(iteration, set())
                if yaml_file.name in iter_targeted:
                    paper["reference_type"] = "citation"
            key = paper_key(paper)
            if not key:
                continue

            # 黑名单检查：跳过已被筛选流程移除的论文
            if key in rejected_keys:
                rejected_skipped += 1
                continue

            # 检查是否与已有素材重复
            if key in materials_keys:
                paper["dedup_source"] = "materials"
                materials_dedup += 1

            if key not in index_map:
                index_map[key] = len(merged)
                merged.append(paper)
                added += 1
                continue

            current_index = index_map[key]
            current_paper = merged[current_index]
            chosen = choose_paper(current_paper, paper)
            # 定向检索标记覆盖：即使 choose_paper 保留了旧条目，也要带上 reference_type
            if paper.get("reference_type") and not chosen.get("reference_type"):
                chosen["reference_type"] = paper["reference_type"]
            if chosen != current_paper:
                merged[current_index] = chosen
                updated += 1

    dump_yaml(output_file, merged)

    grade_counts = Counter(str(paper.get("grade") or "未评估") for paper in merged)
    return {
        "output_file": output_file,
        "total": len(merged),
        "added": added,
        "updated": updated,
        "scanned_files": scanned_files,
        "scanned_papers": scanned_papers,
        "materials_dedup": materials_dedup,
        "rejected_skipped": rejected_skipped,
        "grade_counts": grade_counts,
    }


def check_target_gaps(planning_dir: Path, merged: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """比对各 iter 的 search_tasks.json 中 target_title，对未命中项生成 NOT_FOUND 条目。

    遍历所有 iter-N/search_tasks.json，对每个带 target_title 的任务：
    检查 merged 中是否存在标题相似度 >= 0.85 且年份一致的论文。
    不存在则生成 grade=NOT_FOUND 的条目。
    """
    not_found_entries: list[dict[str, Any]] = []
    seen_titles: set[str] = set()

    temp_dir = planning_dir / "temp"
    if not temp_dir.exists():
        return not_found_entries

    for iter_dir in sorted(temp_dir.glob("iter-*"), key=lambda p: int(p.name.split("-")[-1])):
        tasks_file = iter_dir / "search_tasks.json"
        if not tasks_file.exists():
            continue

        try:
            with open(tasks_file, "r", encoding="utf-8") as f:
                tasks_config = json.load(f)
        except Exception:
            continue

        tasks = tasks_config.get("tasks", [])
        for task in tasks:
            target_title = task.get("target_title")
            if not target_title:
                continue

            target_norm = normalize_for_match(target_title)
            if not target_norm or target_norm in seen_titles:
                continue
            seen_titles.add(target_norm)

            target_year = str(task.get("target_year", "") or "").strip()

            # 与已合并论文比对（跳过 NOT_FOUND 条目，避免自匹配）
            matched = False
            for paper in merged:
                if paper.get("grade") == "NOT_FOUND":
                    continue
                paper_title = paper.get("title", "") or ""
                paper_title_norm = normalize_for_match(paper_title)
                paper_year = str(paper.get("year", "") or "").strip()

                score = SequenceMatcher(None, target_norm, paper_title_norm).ratio()
                # 年份匹配：精确匹配或 ±1 年（容忍版本/版本次年差异）
                year_ok = not target_year or not paper_year
                if not year_ok:
                    try:
                        year_ok = abs(int(target_year) - int(paper_year)) <= 1
                    except ValueError:
                        year_ok = target_year == paper_year

                if score >= 0.85 and year_ok:
                    matched = True
                    break

            if not matched:
                entry: dict[str, Any] = {
                    "title": target_title,
                    "year": int(target_year) if target_year.isdigit() else target_year or None,
                    "authors": [],
                    "grade": "NOT_FOUND",
                    "reference_type": "citation",
                    "source_file": "NOT_FOUND",
                    "_uid": hashlib.md5(f"{target_title}|".encode("utf-8")).hexdigest()[:12],
                }
                not_found_entries.append(entry)

    return not_found_entries


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="合并检索结果为 merged-papers.yaml")
    parser.add_argument("--planning-dir", required=True, help="planning 目录路径，例如 topics/选题/planning")
    parser.add_argument("--output", help="输出文件路径，默认 <planning-dir>/merged-papers.yaml")
    parser.add_argument("--no-existing", action="store_true", help="忽略已有 merged-papers.yaml，从 temp 目录重建")
    parser.add_argument("--include-low-grade", action="store_true", help="同时保留 P2/P3 论文")
    parser.add_argument("--skip-html", action="store_true", help="跳过合并后自动重建 HTML 下载页")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    planning_dir = Path(args.planning_dir).resolve()
    output_file = Path(args.output).resolve() if args.output else planning_dir / "merged-papers.yaml"

    if not planning_dir.exists():
        print(f"错误: planning 目录不存在: {planning_dir}")
        return 1

    summary = merge_results(
        planning_dir=planning_dir,
        output_file=output_file,
        include_existing=not args.no_existing,
        include_low_grade=args.include_low_grade,
    )

    print(f"输出文件: {summary['output_file']}")
    print(f"扫描 YAML 文件: {summary['scanned_files']}")
    print(f"扫描论文条目: {summary['scanned_papers']}")
    print(f"新增论文: {summary['added']}")
    print(f"更新论文: {summary['updated']}")
    print(f"总论文数: {summary['total']}")
    if summary['materials_dedup']:
        print(f"与已有素材重复: {summary['materials_dedup']}")
    if summary.get('rejected_skipped'):
        print(f"跳过已拒绝论文: {summary['rejected_skipped']}")
    print("等级分布:")
    for grade in ["P0", "P1", "P2", "P3", "未评估"]:
        count = summary["grade_counts"].get(grade, 0)
        if count:
            print(f"  {grade}: {count}")

    # 缺口比对：检查 search_tasks.json 中 target_title 的命中情况
    merged_data = load_yaml(output_file) if output_file.exists() else []
    # 清除旧 NOT_FOUND 条目（每次重新生成，避免新旧叠加重复）
    merged_data = [p for p in merged_data if p.get("grade") != "NOT_FOUND"]
    not_found = check_target_gaps(planning_dir, merged_data)
    if not_found:
        merged_data.extend(not_found)
        dump_yaml(output_file, merged_data)
        print(f"NOT_FOUND 缺口: {len(not_found)} 篇")
        for nf in not_found:
            print(f"  - {nf['title'][:100]}")
    # 更新 summary 以反映 NOT_FOUND 注入后的总数
    summary["total"] = len(merged_data)
    nf_count = summary["grade_counts"].get("NOT_FOUND", 0)
    summary["grade_counts"]["NOT_FOUND"] = nf_count + len(not_found)

    # 合并完成后自动重建 HTML 和 materials/index.md
    if not args.skip_html:
        try:
            from shared.scripts.build_materials_index import finalize_planning
            result = finalize_planning(planning_dir)
            if result["html"]:
                print(f"  HTML 下载页已更新")
            if result["index_md"]:
                print(f"  materials/index.md 已更新")
        except Exception as e:
            print(f"  收尾步骤失败（不影响合并结果）: {e}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
