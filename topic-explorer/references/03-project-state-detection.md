# 项目状态检测

> **权威实现**：`scripts/detect_state.py`——三层检测模型的确定性代码实现。本文档说明设计原理和示例，实际执行应调用脚本而非手动检测。

调用方式：
```bash
uv run python .claude/skills/topic-explorer/scripts/detect_state.py topics/<选题>
```

输出 JSON 结构：`layer0`（阻断检查）→ `layer1`（阶段判定）→ `layer2`（上下文修饰）→ `roundtable_triggers`（圆桌触发）→ `stage3_entry_check`（阶段2完成时）。

---

## 核心原则

**以文件系统实际存在为准**，而非仅依赖 project.json 的状态字段。

所有阶段完成证据统一在 `exploration/` 下。粘性阶段（1++/2/3，产物在 planning/ 和 literature/）通过锚点文件（`.1pp-projected`、`.2-search-planned`、`.3-dialogue-complete`）提供"本轮已完成"的证据令牌。迭代时锚点随 exploration/ 归档，天然干净。

---

## 检测模型：三层结构

### 第零层：阻断型前置检查

硬条件——不满足则不能进入阶段判定。处理完必须重跑第一层。

| 检查 | 条件 | 处理 | 参考 |
|------|------|------|------|
| Schema 版本 | project.json 无 `stages` 字段 | normalizer 格式修补 → 迭代流程 | [07-legacy-migration.md](07-legacy-migration.md) + [09-iteration.md](09-iteration.md) |
| 概念账本 | exploration/ 存在但无 concept-boundary-ledger.md | 概念边界迁移子协议 | [08-concept-ledger-migration.md](08-concept-ledger-migration.md) |
| 项目初始化 | 无 project.json | 创建项目目录，初始化 | — |

### 第一层：阶段判定（exploration/ 文件证据，从高到低）

| # | 检查文件 | 判定 | 下一步 |
|---|---------|------|--------|
| 1 | `roundtable-stage5.md` | 选题完成 | — |
| 2 | `research-proposal.md` | 阶段5 完成 | 触发 5+ 方案审查圆桌 |
| 3 | `optimization-notes.md` | 阶段4 完成 | 进入阶段5 |
| 4 | `roundtable-stage4.md` | 阶段4a 完成 | 链式触发 4b 攻核验证 |
| 5 | `.3-dialogue-complete` | 阶段3 完成 | provisional 立场回访 → 4a |
| 6 | `.2-search-planned` | 阶段2 完成 | 触发阶段3入口检查 |
| 7 | `.1pp-projected` | 阶段1++ 完成 | 进入阶段2 |
| 8 | `roundtable-stage1.md` | 阶段1+ 完成 | 触发 1++ 全局库投影 |
| 9 | `idea-log.md` 且 `最终决定` = 继续探索 | 阶段1 完成 | 触发 1+ 探索性圆桌 |
| — | 以上均不满足 | 新选题 | 开始阶段1 |

**旁注文件排除**：`side-note-*.md` 不参与阶段判定。

**为什么从高到低**：最高阶段文件存在 = 该阶段已完成，下一步由下一阶段文件缺失确定。不依赖表格顺序或标记优先级。

**为什么迭代安全**：锚点文件在 exploration/ 内，迭代时随目录归档。新迭代的 exploration/ 中无旧锚点，不会出现假阳性。

### 第二层：上下文修饰

这些标记不影响阶段判定，只添加执行时的注意事项。新增任何标记只能放这一层。脚本在 `layer2.modifiers` 中输出：

| 标记 type | 条件 | 影响 |
|-----------|------|------|
| `unassociated_topics` | topics/ 下有其他未关联选题 | 提示用户关联 |
| `topic_iterated` | archive/epoch-* 存在 | exploration/ 全量加载含 iteration-brief |
| `iteration_brief_exists` | exploration/iteration-brief.md 存在 | 阶段1 的"用户已知"是 brief 的全部内容 |
| `provisional_pending` | 阶段3/4 + ledger 有 provisional 项 | 进入 4a 前需逐条回访 |
| `ledger_stale` | ledger hash ≠ .state.json 中的 ledger_hash | 概念已更新但文献对话可能过时 |
| `pending_signals` | exploration/.signals/ 中有 status=pending | 有未处理跨选题信号 |
| `legacy_operationalization_plans` | 关联理论选题仍只有旧 `operationalization-plan.md` | 先回 research-designer 迁移为操作化包 |
| `awaiting_application_tests` | 关联理论选题有 `awaiting_application_test` 操作化包 | 加载 `spec.md` + `examples.md`，阶段3后试测 |

---

## 锚点文件规范

| 锚点文件 | 写入时机 | 最小内容 |
|---------|---------|---------|
| `.1pp-projected` | 1++ 七步完成后 | 完成时间、fingerprint 路径、导入论文数 |
| `.2-search-planned` | search-planner 输出后 | 完成时间、strategy 路径、检索摘要、**PDF 下载状态** |
| `.3-dialogue-complete` | paper-pipeline 产出 6 文件后 | 完成时间、literature/ 文件清单、对话摘要 |

---

## 阶段3入口检查（阶段2→3 转换时强制）

脚本在 stage_label="阶段2 完成" 时额外输出 `stage3_entry_check`：

```json
{
  "materials_count": 31,
  "state_total_materials_count": 31,
  "new_materials_detected": false,
  "pdfs_in_planning_articles": 0,
  "recommendation": "no_new_content",
  "options": [
    {"key": "B", "label": "跳过阶段3", "desc": "使用现有文献文件直接进入阶段4"},
    {"key": "C", "label": "强制重跑 stage-b-only", "desc": "概念框架已更新但论文未变时使用"},
    {"key": "D", "label": "其他", "desc": "用户自定义"}
  ]
}
```

**PDF 下载门禁（硬条件）**：本轮检索有新结果但 PDF 未下载 → 禁止进入 Phase 4。理由：Phase 4 没有增量模式，需全部论文就绪后一次性完成。

---

## 阶段判定示例

### 示例1：首轮选题，阶段1+ 完成

```
exploration/idea-log.md ✓（最终决定 = 继续探索）
exploration/roundtable-stage1.md ✓
exploration/concept-boundary-ledger.md ✓
```

从高到低：检查 1-7 均不命中 → 检查 8 命中 → **阶段1+ 完成** → 触发 1++

### 示例2：迭代后，阶段1+ 完成

```
archive/epoch-1/exploration/（上一轮归档）
exploration/iteration-brief.md ✓
exploration/idea-log.md ✓
exploration/roundtable-stage1.md ✓
planning/search-strategy-v1.md（上一轮保留，无锚点）
literature/（上一轮保留，6文件完整但无锚点）
```

从高到低：检查 1-4 不命中 → 检查 5 不命中（无锚点） → 检查 6-7 不命中 → 检查 8 命中 → **阶段1+ 完成** ✓

### 示例3：迭代后，第二轮阶段3 完成

```
archive/epoch-1/exploration/（第一轮归档）
exploration/iteration-brief.md ✓
exploration/.1pp-projected ✓（本轮新写）
exploration/.2-search-planned ✓（本轮新写）
exploration/.3-dialogue-complete ✓（本轮新写）
```

从高到低：检查 1-4 不命中 → 检查 5 命中 → **阶段3 完成** ✓

---

## 常见问题

### Q1: 为什么不直接检查 literature/ 或 planning/ 文件？

它们跨迭代保留（粘性），无法区分"本轮的"和"上一轮的"。锚点文件在 exploration/ 内，随迭代归档，天然区分。

### Q2: project.json 与文件系统不一致？

以文件系统（脚本输出）为准。

### Q3: 检测到旧版 project.json（无 `stages` 字段）？

第零层处理：先 normalizer 格式修补，再进入迭代流程。

### Q4: 锚点文件被意外删除怎么办？

锚点文件被删 = 该阶段视为未完成。用户可手动补写或重新执行该阶段。锚点是轻量标记，重新生成成本低。
