# 项目状态检测详细说明

本文档提供 topic-explorer 项目状态检测的详细逻辑。

---

## 核心原则

**以文件系统实际存在为准**，而非仅依赖 project.json 的状态字段。

所有阶段完成证据统一在 `exploration/` 下。粘性阶段（1++/2/3，产物在 planning/ 和 literature/）通过锚点文件（`.1pp-projected`、`.2-search-planned`、`.3-dialogue-complete`）提供"本轮已完成"的证据令牌。迭代时锚点随 exploration/ 归档，天然干净。

---

## 检测模型：三层结构

### 第零层：阻断型前置检查

硬条件——不满足则不能进入阶段判定。处理完必须重跑第一层。

#### 检查 0.1：Schema 版本

**条件**：project.json 存在但无 `stages` 字段

**处理**：
- 先执行 Normalizer 格式修补（见 [07-legacy-migration.md](07-legacy-migration.md)）
- 再进入迭代流程（见 [09-iteration.md](09-iteration.md)）
- 处理完重跑检测

#### 检查 0.2：概念账本存在性

**条件**：`exploration/` 存在但无 `exploration/concept-boundary-ledger.md`

**处理**：触发概念边界迁移子协议（见 [08-concept-ledger-migration.md](08-concept-ledger-migration.md)），处理完重跑检测

#### 检查 0.3：项目初始化

**条件**：无 `project.json`

**处理**：创建项目目录，初始化 project.json

---

### 第一层：阶段判定（exploration/ 文件证据，从高到低）

全部证据在 `exploration/` 下，迭代时随目录归档。检测只需检查文件存在性，无需比较时间戳或区分首轮/迭代。

| # | 检查文件 | 判定 | 下一步 |
|---|---------|------|--------|
| 1 | `exploration/roundtable-stage5.md` | 选题完成 | — |
| 2 | `exploration/research-proposal.md` | 阶段5 完成 | 触发 5+ 方案审查圆桌 |
| 3 | `exploration/optimization-notes.md` | 阶段4 完成 | 进入阶段5 |
| 4 | `exploration/roundtable-stage4.md` | 阶段4a 完成 | 链式触发 4b 攻核验证 |
| 5 | `exploration/.3-dialogue-complete` | 阶段3 完成 | provisional 立场回访 → 4a |
| 6 | `exploration/.2-search-planned` | 阶段2 完成 | 触发阶段3入口检查 |
| 7 | `exploration/.1pp-projected` | 阶段1++ 完成 | 进入阶段2 |
| 8 | `exploration/roundtable-stage1.md` | 阶段1+ 完成 | 触发 1++ 全局库投影 → 阶段2 |
| 9 | `exploration/idea-log.md` 且 `最终决定` = 继续探索 | 阶段1 完成 | 触发 1+ 探索性圆桌 |
| — | 以上均不满足 | 新选题 | 开始阶段1 |

**旁注文件排除**：`exploration/side-note-*.md` 不参与阶段判定。

**为什么从高到低**：最高阶段文件存在 = 该阶段已完成，下一步由下一阶段文件缺失确定。不依赖表格顺序或标记优先级。

**为什么迭代安全**：锚点文件（`.1pp-projected`、`.2-search-planned`、`.3-dialogue-complete`）在 `exploration/` 内，迭代时随目录归档。新迭代的 exploration/ 中无旧锚点，不会出现"上一轮的 literature/ 被视为本轮阶段3"的假阳性。

---

### 第二层：上下文修饰

这些标记不影响阶段判定，只添加执行时的注意事项。新增任何标记只能放这一层。

| 标记 | 条件 | 影响 |
|------|------|------|
| 选题已迭代 | `archive/epoch-*` 存在 | exploration/ 全量加载时自然包含 `iteration-brief.md` |
| 迭代知识锚点 | `exploration/iteration-brief.md` 存在 | 阶段1 的"用户已知"是 brief 的全部内容 |
| provisional 待回访 | 阶段3完成 + ledger 有 provisional 项 | 进入 4a 前需逐条回访 |

---

## 锚点文件规范

粘性阶段（1++/2/3）完成后写入 exploration/ 下的锚点文件：

| 锚点文件 | 写入时机 | 最小内容 |
|---------|---------|---------|
| `.1pp-projected` | 1++ 七步完成后 | 完成时间、fingerprint 路径、导入论文数 |
| `.2-search-planned` | search-planner 输出 search-strategy 后 | 完成时间、strategy 路径、检索方向摘要、**PDF 下载状态（已下载数 / 检索保留数）** |
| `.3-dialogue-complete` | paper-pipeline 产出 literature/ 6文件后 | 完成时间、literature/ 文件清单、对话摘要 |

---

## 阶段3入口检查（阶段2→3 转换时强制）

阶段2完成进入阶段3前，**必须**检查是否有新论文需要处理。检索找到论文 ≠ PDF 已下载，盲目调用 paper-pipeline 只会重生成已有文献对话。

### 检查步骤

1. 读取 `literature/.state.json` 获取 `total_materials_count`（上次 pipeline 处理数）
2. 统计 `materials/` 中实际论文目录数（排除 `deprecated`、`failed`、`logs`、`index.md` 等非论文目录）
3. 检查 `planning/articles/` 是否有 PDF 文件
4. 读取 `.2-search-planned` 中的 PDF 下载状态字段

### 判定逻辑

```
materials 论文数 > .state.json 已处理数？
  ├─ 是 → 有新论文待处理。告知用户增量（新增 N 篇），进入阶段3
  └─ 否 → planning/articles/ 有新 PDF？
            ├─ 是 → 有新 PDF。告知用户，进入阶段3（需先跑 stage A）
            └─ 否 → 无新内容可处理。展示以下选项让用户选择：
                      A. 下载检索到的论文 PDF（如检索找到但未下载）
                      B. 跳过阶段3，使用现有文献文件直接进入阶段4
                      C. 强制重跑 stage-b-only（如概念框架已更新但论文未变）
                      D. 其他（用户自定义）
```

### 设计理由

search-planner 检索到的论文可能只写入了 `merged-papers.yaml` 而未下载 PDF。阶段3入口检查确保 paper-pipeline 每次运行都有实质增量，避免浪费计算资源和用户时间。

### 与迭代的关系

迭代后 literature/ 保留但 `.3-dialogue-complete` 已归档。此时 `.state.json` 可能记录了旧迭代的处理数，检查以 materials/ 实际论文数为准。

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

从高到低：检查 1-4 不命中 → 检查 5（`.3-dialogue-complete`）不命中（上轮无锚点） → 检查 6（`.2-search-planned`）不命中 → 检查 7（`.1pp-projected`）不命中 → 检查 8 命中 → **阶段1+ 完成** ✓

### 示例3：迭代后，第二轮阶段3 完成

```
archive/epoch-1/exploration/（第一轮归档）
exploration/iteration-brief.md ✓
exploration/idea-log.md ✓
exploration/roundtable-stage1.md ✓
exploration/.1pp-projected ✓（本轮新写）
exploration/.2-search-planned ✓（本轮新写）
exploration/.3-dialogue-complete ✓（本轮新写）
planning/search-strategy-v2.md（本轮新生成）
literature/（本轮新产出，6文件完整）
```

从高到低：检查 1-4 不命中 → 检查 5（`.3-dialogue-complete`）命中 → **阶段3 完成** ✓

---

## 常见问题

### Q1: 为什么不直接检查 literature/ 或 planning/ 文件？

它们跨迭代保留（粘性），无法区分"本轮的"和"上一轮的"。锚点文件在 exploration/ 内，随迭代归档，天然区分。

### Q2: project.json 与文件系统不一致？

以文件系统为准。检测完成后更新 project.json。

### Q3: 检测到旧版 project.json（无 `stages` 字段）？

第零层处理：先 normalizer 格式修补，再进入迭代流程。

### Q4: 锚点文件被意外删除怎么办？

锚点文件被删 = 该阶段视为未完成。用户可手动补写或重新执行该阶段。锚点是轻量标记，重新生成成本低。
