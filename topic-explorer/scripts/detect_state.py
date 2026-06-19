#!/usr/bin/env python3
"""
Topic state detection for topic-explorer skill.

Implements the three-layer detection model:
  Layer 0: Blocking pre-checks (schema version, ledger existence, project init)
  Layer 1: Stage determination (file evidence, high-to-low)
  Layer 2: Context modifiers (informational, do not affect stage)

Output: JSON to stdout with full detection result.

Usage:
  uv run python .claude/skills/topic-explorer/scripts/detect_state.py topics/<topic>
  uv run python .claude/skills/topic-explorer/scripts/detect_state.py /absolute/path/to/topic
"""

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read_frontmatter(filepath: Path) -> dict[str, str]:
    """Read YAML-like frontmatter from a markdown file (between --- fences).

    Note: Uses simple colon-split parsing, not full YAML. Adequate for flat
    key:value frontmatter but will not handle nested structures or special
    characters. If frontmatter becomes complex, migrate to yaml.safe_load.
    """
    try:
        text = filepath.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("---", 3)
    if end == -1:
        return {}
    frontmatter = {}
    for line in text[3:end].strip().split("\n"):
        line = line.strip()
        if ":" in line:
            key, _, val = line.partition(":")
            frontmatter[key.strip()] = val.strip()
    return frontmatter


def _find_section(text: str, header: str) -> Optional[str]:
    """Extract content under a markdown `## Header` until next `#` header or EOF."""
    pattern = rf"^##\s+{re.escape(header)}\s*$"
    m = re.search(pattern, text, re.MULTILINE)
    if not m:
        return None
    start = m.end()
    next_section = re.search(r"^##\s+", text[start:], re.MULTILINE)
    end = start + next_section.start() if next_section else len(text)
    return text[start:end].strip()


def _sha256_file(filepath: Path) -> str:
    """SHA-256 hex digest of a file's contents."""
    return hashlib.sha256(filepath.read_bytes()).hexdigest()


def _try_read_json(filepath: Path) -> Optional[dict]:
    """Read a JSON file, returning None on any error."""
    try:
        return json.loads(filepath.read_text(encoding="utf-8"))
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Layer 0 — Blocking pre-checks
# ---------------------------------------------------------------------------

def _layer0_prechecks(topic_path: Path, project_json: Optional[dict]) -> list[dict]:
    """Return list of blocking issues. Empty list = no blockers."""
    blockers = []

    # Check 0.1: project.json exists but no 'stages' field (legacy format)
    if project_json is not None and "stages" not in project_json:
        blockers.append({
            "check": "legacy_schema",
            "severity": "blocking",
            "message": "project.json 无 stages 字段（旧格式）",
            "resolution": "normalizer 格式修补 → 迭代流程",
            "ref": "references/07-legacy-migration.md + references/09-iteration.md",
        })

    # Check 0.2: exploration/ exists but no concept-boundary-ledger.md
    exploration_dir = topic_path / "exploration"
    if exploration_dir.is_dir() and not (exploration_dir / "concept-boundary-ledger.md").exists():
        blockers.append({
            "check": "missing_ledger",
            "severity": "blocking",
            "message": "exploration/ 存在但无 concept-boundary-ledger.md",
            "resolution": "概念边界迁移子协议",
            "ref": "references/08-concept-ledger-migration.md",
        })

    # Check 0.3: No project.json → need init
    if project_json is None:
        blockers.append({
            "check": "no_project_json",
            "severity": "blocking",
            "message": "无 project.json，需要初始化项目",
            "resolution": "创建项目目录，初始化 project.json",
            "ref": None,
        })

    return blockers


# ---------------------------------------------------------------------------
# Layer 1 — Stage determination (high-to-low, file evidence)
# ---------------------------------------------------------------------------

# Each entry: (check_file, stage_label, next_action, needs_extra_condition)
# needs_extra_condition is a callable(topic_path) -> bool, or None
_STAGE_CHECKS = [
    # (file_relative_to_exploration, stage_label, next_action, extra_condition)
    ("roundtable-stage5.md", "选题完成", None, None),
    ("research-proposal.md", "阶段5 完成", "触发 5+ 方案审查圆桌", None),
    ("optimization-notes.md", "阶段4 完成", "进入阶段5", None),
    ("roundtable-stage4.md", "阶段4a 完成", "链式触发 4b 攻核验证", None),
    # Stage 3+ / 3 split handled dynamically in _layer1_determine()
    (".2-search-planned", "阶段2 完成", "触发阶段3入口检查", None),
    (".1pp-projected", "阶段1++ 完成", "进入阶段2", None),
    ("roundtable-stage1.md", "阶段1+ 完成", "触发 1++ 全局库投影", None),
]


def _check_idea_log_has_decision(topic_path: Path) -> bool:
    """Check if idea-log.md has '最终决定' section (deterministic check only).

    Only checks section EXISTENCE. Interpreting WHAT the decision says
    (continue/pause/abandon) is a semantic judgment left to Claude.
    """
    idea_log = topic_path / "exploration" / "idea-log.md"
    if not idea_log.exists():
        return False
    try:
        text = idea_log.read_text(encoding="utf-8")
    except Exception:
        return False
    section = _find_section(text, "最终决定")
    return section is not None


def _layer1_determine(topic_path: Path) -> dict:
    """Determine current stage from file evidence (high-to-low)."""
    exploration_dir = topic_path / "exploration"

    for check_file, stage_label, next_action, _extra in _STAGE_CHECKS:
        if (exploration_dir / check_file).exists():
            return {
                "current_stage": stage_label,
                "evidence_file": f"exploration/{check_file}",
                "next_action": next_action,
            }

    # Stage 3 / 3+ split: .3-dialogue-complete exists → check for digest
    if (exploration_dir / ".3-dialogue-complete").exists():
        digest_path = exploration_dir / "literature-digest.md"
        if not digest_path.exists():
            return {
                "current_stage": "阶段3 完成（Stage 3+ 待完成）",
                "evidence_file": "exploration/.3-dialogue-complete（literature-digest.md 缺失）",
                "next_action": "生成 Stage 3+ 文献消化（读取 literature/ 全量，写入 exploration/literature-digest.md）",
            }
        else:
            return {
                "current_stage": "阶段3+ 完成",
                "evidence_file": "exploration/.3-dialogue-complete + exploration/literature-digest.md",
                "next_action": "provisional 立场回访 → 4a",
            }

    # Check: idea-log.md with decision section exists
    if _check_idea_log_has_decision(topic_path):
        return {
            "current_stage": "阶段1 完成",
            "evidence_file": "exploration/idea-log.md（最终决定已记录，Claude 需确认决定内容）",
            "next_action": "Claude 读取最终决定内容 → 继续探索则触发 1+ 圆桌，否则按决定处理",
        }

    # Nothing matches → new topic
    return {
        "current_stage": "新选题",
        "evidence_file": None,
        "next_action": "开始阶段1（协作探索）",
    }


# ---------------------------------------------------------------------------
# Layer 2 — Context modifiers
# ---------------------------------------------------------------------------

def _count_materials(topic_path: Path) -> int:
    """Count actual paper directories under materials/ (excluding special dirs)."""
    materials_dir = topic_path / "materials"
    if not materials_dir.is_dir():
        return 0
    excluded = {"deprecated", "failed", "logs"}
    count = 0
    for entry in materials_dir.iterdir():
        if entry.is_dir() and entry.name not in excluded:
            # Also skip files like index.md
            count += 1
        elif entry.is_file() and entry.name == "index.md":
            continue
    return count


def _ledger_provisional_count(ledger_path: Path) -> int:
    """Count concepts still in 'provisional' status in the ledger.

    Uses regex matching — deterministic count of pattern matches.
    Note: may overcount due to:
    - Changelog text like 'provisional → calibrated' or 'provisional → search-informed'
    - Discussion of provisional items in roundtable summaries
    - Comparison tables showing status transitions (e.g. | concept | provisional | ... | calibrated |)
    Claude should cross-check counts > 2 against actual ledger content,
    specifically counting only the current-status field of each concept entry.
    """
    if not ledger_path.exists():
        return 0
    try:
        text = ledger_path.read_text(encoding="utf-8")
    except Exception:
        return 0
    count = 0
    for pattern in [
        r"\*\*状态\*?\*?\s*[:：]\s*provisional",
        r"\*\*当前状态\*?\*?\s*[:：]\s*provisional",
    ]:
        count += len(re.findall(pattern, text, re.IGNORECASE))
    return count


def _check_pending_signals(topic_path: Path) -> list[dict]:
    """Check exploration/.signals/ for pending cross-topic signals."""
    signals_dir = topic_path / "exploration" / ".signals"
    if not signals_dir.is_dir():
        return []
    pending = []
    for signal_file in signals_dir.iterdir():
        if not signal_file.suffix in (".md",):
            continue
        fm = _read_frontmatter(signal_file)
        if fm.get("status") == "pending":
            pending.append({
                "file": str(signal_file.relative_to(topic_path)),
                "from": fm.get("from", "unknown"),
                "date": fm.get("date", "unknown"),
            })
    return pending


def _check_operationalization_plans(
    topic_path: Path, project_json: Optional[dict]
) -> list[dict]:
    """Check related_topics for theory topics with operationalization packets awaiting application tests."""
    if not project_json:
        return []
    related = project_json.get("related_topics", [])
    if not related:
        return []

    results = []
    repo_root = topic_path.parent  # topics/ directory
    for rt in related:
        rt_path = _normalize_related_path(rt)
        # Resolve relative to repo root
        if not os.path.isabs(rt_path):
            rt_full = repo_root.parent / rt_path
        else:
            rt_full = Path(rt_path)

        spec_file = rt_full / "design" / "operationalization" / "spec.md"
        examples_file = rt_full / "design" / "operationalization" / "examples.md"
        legacy_file = rt_full / "design" / "operationalization-plan.md"
        if not spec_file.exists():
            if legacy_file.exists():
                results.append({
                    "topic_path": rt_path,
                    "legacy_file": str(legacy_file.relative_to(repo_root.parent)),
                    "status": "legacy_migration_required",
                })
            continue
        fm = _read_frontmatter(spec_file)
        if fm.get("status") == "awaiting_application_test":
            results.append({
                "topic_path": rt_path,
                "spec_file": str(spec_file.relative_to(repo_root.parent)),
                "examples_file": str(examples_file.relative_to(repo_root.parent)) if examples_file.exists() else None,
                "status": "awaiting_application_test",
            })

    return results


def _normalize_related_path(rt) -> str:
    """Normalize a related_topic entry to a path string. Handles both dict and string formats."""
    if isinstance(rt, dict):
        return rt.get("path", "")
    return str(rt)


# L3 destroy depth pattern in card changelog
_L3_DEPTH_PATTERN = re.compile(r"\|\s*L3\s*\|")


def _check_card_destroy_depth_l3(topic_path: Path) -> list[dict]:
    """Scan execution/analysis/cards/*.md changelog for depth: L3 markers.

    Only scans the §5 Change Log section of each card for table rows containing
    'L3' in the depth column. Returns list of cards with L3 markers.

    This is a deterministic text scan — no semantic judgment.
    """
    cards_dir = topic_path / "execution" / "analysis" / "cards"
    if not cards_dir.is_dir():
        return []

    l3_cards = []
    for card_file in sorted(cards_dir.glob("*.md")):
        if card_file.name.startswith("."):
            continue
        try:
            content = card_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        # Find the changelog section
        changelog = _find_section(content, "Change Log")
        if not changelog:
            # Try alternate header
            changelog = _find_section(content, "变更日志")
        if not changelog:
            continue

        # Scan for L3 depth markers in table rows
        if _L3_DEPTH_PATTERN.search(changelog):
            fm = _read_frontmatter(card_file)
            # Extract trigger info from the matching row (best-effort)
            trigger = None
            affected = None
            for line in changelog.split("\n"):
                if _L3_DEPTH_PATTERN.search(line):
                    parts = [p.strip() for p in line.split("|")]
                    # Table row: | Version | Date | Change | Reason | depth | trigger | affected |
                    if len(parts) >= 8:
                        trigger = parts[6] if len(parts) > 6 else None
                        affected = parts[7] if len(parts) > 7 else None
                    break

            l3_cards.append({
                "card_id": fm.get("card_id", card_file.stem),
                "file": str(card_file.relative_to(topic_path)),
                "trigger": trigger,
                "affected": affected,
            })

    return l3_cards


def _layer2_modifiers(
    topic_path: Path, project_json: Optional[dict], stage_label: str
) -> list[dict]:
    """Collect context modifiers (Layer 2). These do NOT affect stage determination."""
    modifiers = []

    # --- Cross-topic association prompt ---
    if project_json:
        related = project_json.get("related_topics", [])
        all_topics = [d.name for d in topic_path.parent.iterdir() if d.is_dir()]
        # Check if there are unassociated topics
        associated_paths = {_normalize_related_path(rt) for rt in related}
        unassociated = []
        for t in all_topics:
            candidate = f"topics/{t}"
            if candidate not in associated_paths and candidate != f"topics/{topic_path.name}":
                unassociated.append(candidate)
        if unassociated:
            modifiers.append({
                "type": "unassociated_topics",
                "message": f"有 {len(unassociated)} 个未关联的选题",
                "candidates": unassociated,
            })

    # --- Iteration marker ---
    archive_epochs = list((topic_path / "exploration" / "archive").glob("epoch-*"))
    if archive_epochs:
        modifiers.append({
            "type": "topic_iterated",
            "message": f"选题已迭代过（{len(archive_epochs)} 个 epoch）",
            "epochs": [e.name for e in sorted(archive_epochs)],
        })

    # --- Iteration brief ---
    iteration_brief = topic_path / "exploration" / "iteration-brief.md"
    if iteration_brief.exists():
        modifiers.append({
            "type": "iteration_brief_exists",
            "message": "迭代知识锚点存在，阶段1 的'用户已知'是 brief 的全部内容",
        })

    # --- Provisional ledger items (only relevant when stage >= 3) ---
    if "阶段3" in stage_label or "阶段4" in stage_label:
        ledger = topic_path / "exploration" / "concept-boundary-ledger.md"
        prov_count = _ledger_provisional_count(ledger)
        if prov_count > 0:
            modifiers.append({
                "type": "provisional_pending",
                "message": f"ledger 中有 {prov_count} 个 provisional 项，进入 4a 前需逐条回访（此计数为正则匹配上界，Claude 必须交叉验证：仅统计每个概念条目的「当前状态」字段，排除 changelog / 对比表格中的历史状态文本）",
                "provisional_count": prov_count,
                "confidence": "upper_bound",
                "cross_check_guidance": "Open concept-boundary-ledger.md, count only entries where 当前状态 == provisional; changelog and comparison tables are excluded.",
            })

    # --- Ledger vs literature staleness check ---
    ledger = topic_path / "exploration" / "concept-boundary-ledger.md"
    state_json = topic_path / "literature" / ".state.json"
    if ledger.exists() and state_json.exists():
        state = _try_read_json(state_json)
        if state and "ledger_hash" in state:
            current_hash = _sha256_file(ledger)
            stored_hash = state["ledger_hash"]
            if current_hash != stored_hash:
                modifiers.append({
                    "type": "ledger_stale",
                    "message": "概念框架已更新但文献对话可能过时，建议重跑 stage-b-only",
                    "current_ledger_hash": current_hash,
                    "stored_ledger_hash": stored_hash,
                })

    # --- Literature digest freshness check ---
    digest_path = topic_path / "exploration" / "literature-digest.md"
    if digest_path.exists() and state_json.exists():
        digest_fm = _read_frontmatter(digest_path)
        state = _try_read_json(state_json)
        if digest_fm and state:
            stale_reasons = []
            # Check context_hash match
            digest_ctx = digest_fm.get("context_hash", "")
            current_ctx = state.get("context_hash", "")
            if digest_ctx and current_ctx and digest_ctx != current_ctx:
                stale_reasons.append("context_hash 不匹配（上游 exploration/ 已变更）")
            # Check materials_hash match
            digest_mats = digest_fm.get("materials_hash", "")
            current_mats = state.get("materials_hash", "")
            if digest_mats and current_mats and digest_mats != current_mats:
                stale_reasons.append("materials_hash 不匹配（论文素材已变更）")
            if stale_reasons:
                modifiers.append({
                    "type": "digest_stale",
                    "message": f"文献消化已过期：{'; '.join(stale_reasons)}。"
                               f"建议重新生成 Stage 3+ 文献消化后评估对阶段4/5的影响。",
                    "stale_reasons": stale_reasons,
                })

    # --- Pending cross-topic signals ---
    pending_signals = _check_pending_signals(topic_path)
    if pending_signals:
        modifiers.append({
            "type": "pending_signals",
            "message": f"有 {len(pending_signals)} 个未处理的跨选题信号",
            "signals": pending_signals,
        })

    # --- Operationalization packets awaiting application tests ---
    op_plans = _check_operationalization_plans(topic_path, project_json)
    legacy_plans = [p for p in op_plans if p.get("status") == "legacy_migration_required"]
    active_packets = [p for p in op_plans if p.get("status") == "awaiting_application_test"]

    if legacy_plans:
        modifiers.append({
            "type": "legacy_operationalization_plans",
            "message": "关联理论选题仍使用旧的操作化单文件；先回 research-designer 迁移为操作化包，再做应用端试测。",
            "plans": legacy_plans,
        })

    if active_packets:
        entry = {
            "type": "awaiting_application_tests",
            "message": "关联理论选题有待应用端试测的操作化包，本轮将在其概念框架下工作。引用 shared/cross-topic-validation.md",
            "plans": active_packets,
            "stage": stage_label,
        }
        modifiers.append(entry)

    # --- Card L3 destruction depth markers (pending archive proposal) ---
    l3_markers = _check_card_destroy_depth_l3(topic_path)
    if l3_markers:
        modifiers.append({
            "type": "pending_archive_proposal",
            "message": f"有 {len(l3_markers)} 张卡片标记了 L3 摧毁深度，exploration/ 前提可能需要迭代",
            "cards": l3_markers,
        })

    return modifiers


# ---------------------------------------------------------------------------
# Stage 3 entry check (transitional, included in output when stage 2 complete)
# ---------------------------------------------------------------------------

def _stage3_entry_check(topic_path: Path) -> Optional[dict]:
    """Run stage 3 entry check when transitioning from stage 2.

    Primary data source: planning/ingestion-registry.json (written by paper-pipeline _finalize()).
    Fallback: filesystem scan if registry doesn't exist.
    """
    # Try ingestion registry first (authoritative source from paper-pipeline)
    registry_path = topic_path / "planning" / "ingestion-registry.json"
    registry = _try_read_json(registry_path)

    if registry and registry.get("papers"):
        return _stage3_check_from_registry(topic_path, registry)

    # Fallback: no registry, do basic filesystem check
    return _stage3_check_fallback(topic_path)


def _stage3_check_from_registry(topic_path: Path, registry: dict) -> dict:
    """Stage 3 check using the ingestion registry (preferred path)."""
    papers = registry.get("papers", [])
    total = len(papers)
    phase4_done = registry.get("phase4_completed", False)

    # Count paper states
    with_content = sum(1 for p in papers if p.get("has_content_md"))
    with_reference = sum(1 for p in papers if p.get("has_reference_md"))
    with_summary = sum(1 for p in papers if p.get("has_summary_md"))
    with_translation = sum(1 for p in papers if p.get("has_content_zh"))
    kept = sum(1 for p in papers if p.get("curation") != "remove")

    # Check literature/.state.json for Phase 4 context comparison
    state_json = topic_path / "literature" / ".state.json"
    state = _try_read_json(state_json)
    state_count = state.get("total_materials_count", 0) if state else 0
    processed_bibkeys = set(state.get("processed_bibkeys", [])) if state else set()

    # Precise detection: compare kept bibkeys against Phase 4 processed bibkeys
    kept_bibkeys = set(p["bibkey"] for p in papers if p.get("curation") != "remove")
    if processed_bibkeys:
        genuinely_new = kept_bibkeys - processed_bibkeys
        excluded = processed_bibkeys - kept_bibkeys
        new_materials = len(genuinely_new) > 0
    else:
        # Fallback: old state file without processed_bibkeys
        genuinely_new = set()
        excluded = set()
        new_materials = total > state_count

    result = {
        "materials_count": total,
        "state_total_materials_count": state_count,
        "kept_papers": kept,
        "phase4_processed_count": len(processed_bibkeys) if processed_bibkeys else state_count,
        "genuinely_new_count": len(genuinely_new) if processed_bibkeys else (total - state_count if new_materials else 0),
        "excluded_count": len(excluded) if processed_bibkeys else 0,
        "new_materials_detected": new_materials,
        "with_content_md": with_content,
        "with_reference_md": with_reference,
        "with_summary_md": with_summary,
        "with_translation": with_translation,
        "phase4_completed": phase4_done,
        "source": "ingestion-registry",
    }

    # Determine what phase paper-pipeline needs to run next
    # (mirroring paper_pipeline._detect_next_phase logic)
    if with_reference == 0:
        result["recommendation"] = "enter_stage3"
        result["message"] = (
            f"入库 {total} 篇论文，尚无 reference.md，"
            f"需运行 paper-pipeline（从 Phase 2 开始）"
        )
        result["blocking"] = False
    elif with_summary < kept:
        missing = kept - with_summary
        result["recommendation"] = "enter_stage3"
        result["message"] = (
            f"入库 {total} 篇论文（保留 {kept} 篇），{missing} 篇缺少 summary.md，"
            f"需运行 paper-pipeline Phase 3-4"
        )
        result["blocking"] = False
    elif phase4_done and not new_materials:
        result["recommendation"] = "no_new_content"
        if processed_bibkeys:
            excluded_note = f"，{len(excluded)} 篇已从注册表移除" if excluded else ""
            result["message"] = (
                f"注册表 {total} 篇（保留 {kept} 篇），Phase 4 已处理 {len(processed_bibkeys)} 篇{excluded_note}。"
                f"无需重跑 paper-pipeline。"
            )
        else:
            result["message"] = (
                f"全部 {total} 篇论文已处理完毕，Phase 4 已完成。"
                f"无需重跑 paper-pipeline。"
            )
        result["options"] = [
            {"key": "B", "label": "跳过阶段3", "desc": "使用现有文献文件直接进入阶段4"},
            {"key": "C", "label": "强制重跑 Phase 4", "desc": "概念框架已更新但论文未变时使用"},
            {"key": "D", "label": "其他", "desc": "用户自定义"},
        ]
        result["blocking"] = False
    elif phase4_done and new_materials:
        result["recommendation"] = "enter_stage3"
        if processed_bibkeys:
            excluded_note = f"，{len(excluded)} 篇已从注册表移除" if excluded else ""
            result["message"] = (
                f"注册表 {total} 篇（保留 {kept} 篇），Phase 4 已处理 {len(processed_bibkeys)} 篇，"
                f"新增 {len(genuinely_new)} 篇{excluded_note}。"
                f"运行 paper-pipeline Phase 4。"
            )
        else:
            result["message"] = (
                f"入库 {total} 篇论文（新增 {total - state_count} 篇），"
                f"Phase 4 需要重跑以包含新论文。运行 paper-pipeline Phase 4。"
            )
        result["blocking"] = False
    else:
        result["recommendation"] = "enter_stage3"
        result["message"] = (
            f"入库 {total} 篇论文（保留 {kept} 篇），"
            f"Phase 4 尚未完成。运行 paper-pipeline Phase 4。"
        )
        result["blocking"] = False

    return result


def _stage3_check_fallback(topic_path: Path) -> dict:
    """Fallback check when ingestion registry doesn't exist (filesystem scan)."""
    materials_count = _count_materials(topic_path)
    state_json = topic_path / "literature" / ".state.json"
    state = _try_read_json(state_json)
    state_count = state.get("total_materials_count", 0) if state else 0
    new_materials = materials_count > state_count

    result = {
        "materials_count": materials_count,
        "state_total_materials_count": state_count,
        "new_materials_detected": new_materials,
        "phase4_completed": (topic_path / "literature" / "literature-matrix.md").exists(),
        "source": "filesystem-fallback",
    }

    if new_materials:
        result["recommendation"] = "enter_stage3"
        result["message"] = (
            f"materials/ 中有 {materials_count} 篇论文（新增 {materials_count - state_count} 篇）。"
            f"未找到入库注册表，建议先运行 paper-pipeline 以生成注册表。"
        )
        result["blocking"] = False
    else:
        result["recommendation"] = "no_new_content"
        result["message"] = "无新论文。未找到入库注册表，运行 paper-pipeline 将自动生成。"
        result["options"] = [
            {"key": "B", "label": "跳过阶段3", "desc": "使用现有文献文件直接进入阶段4"},
            {"key": "C", "label": "强制重跑 Phase 4", "desc": "概念框架已更新但论文未变时使用"},
            {"key": "D", "label": "运行 paper-pipeline", "desc": "生成注册表并重跑文献对话"},
        ]
        result["blocking"] = False

    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def detect_state(topic_path: Path) -> dict:
    """Run full three-layer detection and return structured result."""
    result: dict[str, Any] = {
        "topic_path": str(topic_path),
        "detection_time": datetime.now(timezone.utc).isoformat(),
        "layer0": {"blockers": [], "resolved": True},
        "layer1": {},
        "layer2": {"modifiers": []},
    }

    # Load project.json if exists
    project_json_path = topic_path / "project.json"
    project_json = _try_read_json(project_json_path)

    # Layer 0
    blockers = _layer0_prechecks(topic_path, project_json)
    result["layer0"]["blockers"] = blockers
    result["layer0"]["resolved"] = len(blockers) == 0

    # Layer 1
    result["layer1"] = _layer1_determine(topic_path)

    # Layer 2
    stage_label = result["layer1"].get("current_stage", "")
    result["layer2"]["modifiers"] = _layer2_modifiers(topic_path, project_json, stage_label)

    # Stage 3 entry check (only when stage 2 is complete and stage 3 not yet)
    if stage_label == "阶段2 完成":
        result["stage3_entry_check"] = _stage3_entry_check(topic_path)

    # Digest staleness blocker: stale digest prevents clean Stage 4/5 completion
    digest_path = topic_path / "exploration" / "literature-digest.md"
    has_stale_digest = any(
        m.get("type") == "digest_stale"
        for m in result["layer2"]["modifiers"]
    )
    if has_stale_digest and ("阶段4" in stage_label or "阶段5" in stage_label or stage_label == "选题完成"):
        result["layer2"]["digest_blocked"] = True
        result["layer1"]["original_stage"] = stage_label
        result["layer1"]["current_stage"] = f"{stage_label}（digest 过期）"
        result["layer1"]["next_action"] = (
            "重新生成 Stage 3+ 文献消化，然后评估对阶段4/5 产物的影响"
        )

    # Roundtable trigger info
    result["roundtable_triggers"] = _roundtable_triggers(result)

    return result


def _roundtable_triggers(result: dict) -> list[dict]:
    """Determine which roundtables should be triggered based on current state."""
    triggers = []
    stage = result["layer1"].get("current_stage", "")
    next_action = result["layer1"].get("next_action", "")

    if "触发 1+ 探索性圆桌" in (next_action or ""):
        triggers.append({
            "roundtable": "阶段1+ 探索性圆桌",
            "mode": "单议题自由式",
            "trigger": "自动",
            "condition": "idea-log.md 存在且最终决定=继续探索",
        })
    if "触发 5+ 方案审查圆桌" in (next_action or ""):
        triggers.append({
            "roundtable": "阶段5+ 方案审查圆桌",
            "mode": "多议题自由式",
            "trigger": "自动",
            "condition": "research-proposal.md 存在",
        })

    # Check for provisional re-visit (stage 3 → 4 transition)
    if stage == "阶段3 完成":
        for mod in result["layer2"].get("modifiers", []):
            if mod.get("type") == "provisional_pending":
                triggers.append({
                    "roundtable": "阶段3→4 provisional 立场回访",
                    "mode": "逐条回访",
                    "trigger": "自动",
                    "condition": f"ledger 中有 {mod.get('provisional_count', '?')} 个 provisional 项",
                })

    # Topic aligner trigger: stage 5 complete and no .align-proposed marker
    if stage == "选题完成":
        align_marker = Path(result["topic_path"]) / ".align-proposed"
        if not align_marker.exists():
            triggers.append({
                "roundtable": None,
                "type": "topic_aligner",
                "trigger": "auto",
                "message": "方案已形成，建议运行选题对齐检查视角一致性",
                "output": f"topics/{Path(result['topic_path']).name}/alignment/",
            })

    if not triggers:
        triggers.append({"roundtable": None, "mode": None, "trigger": None, "condition": None})

    return triggers


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print("Usage: detect_state.py <topic_path>", file=sys.stderr)
        print("  topic_path: relative (topics/xxx) or absolute path", file=sys.stderr)
        sys.exit(1)

    raw_path = sys.argv[1]

    # Resolve path: if relative, assume it's under current working directory
    topic_path = Path(raw_path)
    if not topic_path.is_absolute():
        topic_path = Path.cwd() / topic_path

    topic_path = topic_path.resolve()
    print(json.dumps(detect_state(topic_path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
