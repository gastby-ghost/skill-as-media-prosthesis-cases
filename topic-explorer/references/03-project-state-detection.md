# 项目状态检测详细说明

本文档提供 topic-explorer 项目状态检测的详细逻辑和实现方法。

---

## 核心原则

**以文件系统实际存在为准**，而非仅依赖 project.json 的状态字段。

project.json 的状态字段可能过期，但文件系统的文件是真实的证据。

---

## 检测逻辑（基于文件系统）

### 检测流程

#### 0. 迁移检测（优先于正常状态检测）

**检查条件**：project.json 是否缺少 `stages` 字段

**处理**：
- 是 → 标记为旧版格式，先执行 Normalizer 格式修补（见 [07-legacy-migration.md](07-legacy-migration.md)），再进入迭代流程（见 [09-iteration.md](09-iteration.md)）
- 否 → 继续正常状态检测

#### 0.1. 迭代知识锚点检测

**检查条件**：选题根目录是否存在 `iteration-brief.md`

**处理**：
- 存在 → 选题已迭代过，`iteration-brief.md` 是已有的知识状态（等价于用户输入）
  - 如果 `exploration/` 为空 → 可从阶段1重新迭代（brief 作为起点）
  - 如果 `exploration/` 有当前工作 → 正常阶段检测，brief 作为已有知识参考
- 不存在 → 首轮选题，继续正常阶段检测

#### 0.5. 概念边界账本迁移检测（跨版本）

**检查条件**：`exploration/concept-boundary-ledger.md` 是否存在

**处理**：
- 存在 → 继续正常阶段检测
- 不存在 → 标记为需要账本迁移

**⚠️ 重要**：阶段文件存在 ≠ 概念边界已完成。例如 `research-proposal.md` 存在不等于概念已 finalized。账本迁移需按 [08-concept-ledger-migration.md](08-concept-ledger-migration.md) 全量扫描→重新审议，不可直接从已有文件推断完成状态。

1. **检查 project.json**（如果存在）
   - 读取但不完全信任其状态字段
   - 用作参考，但不作为判断依据

2. **检查各阶段文件**（按优先级）

   **阶段1：Idea 捕获**
   - 检查：`exploration/idea-log.md`
   - 如果存在 → 标记为阶段1完成

   **阶段2：检索方向**
   - 检查：`planning/search-strategy-v{N}.md`（N ≥ 1）
   - 如果存在 → 标记为阶段2完成
   - 同时记录最新版本号

   **阶段3：文献对话**（关键检查）
   - 检查：`literature/conversation-position.md`
   - 检查：`literature/literature-matrix.md`
   - 检查：`literature/methodology-landscape.md`
   - 检查：`literature/research-gap.md`
   - 检查：`literature/theoretical-framework.md`
   - 检查：`literature/reading-guide.md`
   - **六个文件都存在** → 标记为阶段3完成

   **阶段4：选题优化**
   - 检查：`exploration/optimization-notes.md`
   - 如果存在 → 标记为阶段4完成

   **阶段5：方案形成**
   - 检查：`exploration/research-proposal.md`
   - 如果存在 → 标记为阶段5完成

3. **判断当前阶段**（基于完成的阶段）

   | 已完成的最后阶段 | 当前阶段 | 下一步 |
   |----------------|---------|--------|
   | 无 | 新选题 | 开始阶段1 |
   | 阶段1 | idea-capture 完成 | 阶段1+（探索性圆桌） |
   | 阶段1+ | roundtable-stage1 完成 | 阶段1++（全局库投影）→ 阶段2或3 |
   | 阶段2 | literature-search 完成 | 阶段3 |
   | 阶段3 | literature-dialogue 完成 | **provisional 立场回访 → 阶段4a** |
   | provisional 回访 | ledger provisional 项已处理 | 阶段4a（验证性圆桌） |
   | 阶段4a | roundtable-stage4 完成 | **阶段4b（攻核验证）** |
   | 阶段4b | 攻核结果已判定 | 阶段4c（选题优化） |
   | 阶段4c | optimization 完成 | 阶段5 |
   | 阶段5 | proposal-formation 完成 | research-designer |

   **⚠️ 旁注文件排除规则**：`side-note-*.md` 文件**不参与**阶段状态判定。旁注圆桌是主流程的旁路分支，其存在不改变任何阶段的状态。检测文件时遇到 `side-note-*.md` 应跳过，不影响阶段判断逻辑。

---

## 状态判断表

### 完整状态判断

| 已完成阶段 | 文件证据 | 当前阶段 | 下一步 |
|-----------|----------|----------|--------|
| 无 | - | 新选题 | 开始阶段1 |
| idea-capture | `exploration/idea-log.md`（`最终决定` = 继续探索） | 阶段1完成 | **阶段1+（探索性圆桌）** |
| roundtable-stage1 | `exploration/roundtable-stage1.md` | 阶段1+完成 | 阶段1++（全局库投影）→ 阶段2或3 |
| literature-search | `planning/search-strategy-v{N}.md` | 阶段2完成 | 阶段3 |
| **literature-dialogue** | **`literature/` 6个文件** | **阶段3完成** | **provisional 立场回访** |
| provisional-review | ledger 中所有 provisional 项已处理 | 回访完成 | 阶段4a（验证性圆桌） |
| roundtable-stage4 | `exploration/roundtable-stage4.md` | 阶段4a完成 | **阶段4b（攻核验证）** |
| attack-verification | 攻核结果已写入 `optimization-notes.md` | 阶段4b完成 | 阶段4c（选题优化） |
| optimization | `exploration/optimization-notes.md`（完整版） | 阶段4完成 | 阶段5 |
| proposal-formation | `exploration/research-proposal.md` | 阶段5完成 | research-designer |

### 特殊情况：跳过阶段2

如果用户已有素材库（materials/），可以直接进入阶段3（文献对话），无需阶段2（检索方向）：

**判断条件**：
- ✅ 有 `exploration/idea-log.md`（阶段1完成）
- ✅ 有 `materials/` 目录且包含文献
- ❌ 无 `planning/search-strategy-v{N}.md`

**处理策略**：
- 提示："检测到素材库，是否直接进入文献对话？"
- 如果是 → 直接调用 reference-library
- 如果否 → 先调用 search-planner

---

## 常见问题

### Q1: project.json 状态与文件系统不一致

**问题**：project.json 显示 `current_phase: "idea-capture"`，但 literature/ 目录已有完整输出

**原因**：
- 文献对话完成后，project.json 未更新
- 或手动添加了文献输出文件

**解决**：
- ✅ **以文件系统为准**
- ✅ 更新 project.json 状态
- ✅ 同步 stages 字段

### Q2: 如何判断文献对话是否完成？

**六文件检查**：
```bash
# 方法1：检查六个文件是否存在
ls topics/{选题}/literature/{conversation-position,literature-matrix,methodology-landscape,research-gap,theoretical-framework,reading-guide}.md

# 方法2：统计文件数量
ls topics/{选题}/literature/*.md | wc -l
# 应该 ≥ 6（不含 windows/ 子目录）
```

**判断逻辑**：
- 如果六个文件都存在 → 文献对话完成
- 如果只有部分文件 → 文献对话未完成或失败

### Q3: windows/ 目录是什么？

**说明**：
- `windows/` 目录包含迭代的临时输出文件
- 文件命名格式：`iteration{序号}_{文件名}_{时间戳}.md`
- 这些是历史版本，不是当前有效输出

**有效输出判断**：
- 只检查 literature/ 根目录的五个文件
- 忽略 windows/ 子目录

### Q4: 检测到旧版 project.json（无 `stages` 字段）怎么办？

**问题**：project.json 有 `phase`（数字）、`fullAssessment`、`coreInsight` 等旧字段，但无 `stages` 对象

**说明**：
- 旧版 topic-explorer 使用不同 schema，缺少 `stages`、`current_stage`、`completed_stages` 等字段
- 这不是错误，而是版本差异

**处理**：
- ✅ 先执行 Normalizer 格式修补（见 [07-legacy-migration.md](07-legacy-migration.md)）
- ✅ 格式修补完成后进入迭代流程（见 [09-iteration.md](09-iteration.md)）
- ❌ 不要直接覆盖旧 project.json
- ❌ 不要假设旧文件可以跳过——迭代流程会从所有已有文件中压缩信息

---

## 实现建议

### 在 AI 调用时自动执行

每次 topic-explorer 调用时应：

1. **首先**：调用 `detect_project_state()` 检查文件系统
2. **其次**：根据检测结果决定下一步操作
3. **然后**：如果需要，更新 project.json 状态
4. **最后**：执行相应阶段的任务

### ⚠️ 防止跳过选题优化（阶段4）

**问题**：某些情况下可能从阶段3（文献对话）直接跳到阶段5（方案形成），跳过阶段4（选题优化）

**阶段4的子阶段结构**：

阶段4不是一个单一步骤，而是三个子阶段的链式流程：

```
阶段3完成（文献对话）
    ↓
【provisional 立场回访】— 逐条检查 ledger 中 provisional 项
  ├─ 文献已回答 → 更新状态为 calibrated
  └─ 文献未回答 → 标记为阶段4a 议程输入
    ↓
4a. 验证性圆桌 — 文献作者压力测试研究问题
    输出：exploration/roundtable-stage4.md
    ↓
4b. 攻核验证 — 单点深层爆破核心前提（4a完成后自动链式触发）
    结果写入：exploration/optimization-notes.md
    路由：扛住→4c / 变形→回到4a / 碎了→回到1或3
    ↓
4c. 选题优化 — 协作式讨论，检查研究对象一致性
    完善：exploration/optimization-notes.md
    ↓
阶段5（方案形成）
```

**检测条件**：

当检测到以下情况时：
- ✅ 有文献对话输出（`literature/` 六个文件）
- ❌ 无选题优化文件（`exploration/optimization-notes.md`）

**provisional 立场回访检查**：

在进入阶段4a之前，额外检查 `concept-boundary-ledger.md` 中是否有状态为 `provisional` 的项：
- 如果有 → **先触发 provisional 立场回访**：逐条检查文献是否提供了答案
  - 文献已回答 → 更新状态为 `calibrated`
  - 文献未回答 → 标记为阶段4a 议程输入项
- 如果无 → 直接进入阶段4a

**应提示用户**：

```
【检测到文献对话已完成】

发现文件：
✓ literature/literature-matrix.md
✓ literature/research-gap.md
✓ literature/conversation-position.md

【建议下一步：阶段4a - 验证性圆桌】

基于文献对话结果，从 literature/ 6个文件中提取攻击向量，
邀请相关研究方向的专家（已阅读文献综述）进行压力测试。

文献综述文件：
  - literature/conversation-position.md
  - literature/literature-matrix.md
  - literature/methodology-landscape.md
  - literature/research-gap.md
  - literature/theoretical-framework.md

阶段4a 流程：
  ① 压力概览 — 从文献综述中提取核心挑战，生成攻击向量表
  ② 文献知情专家圆桌 — 基于概览的专家角色压力测试

阶段4的完整流程：
  4a. 验证性圆桌（压力概览 + 专家圆桌）
  4b. 攻核验证（测试核心前提是否致命）
  4c. 选题优化（协作调整选题）

是否现在开始验证性圆桌？
```

**阶段5的前置条件**：

进入阶段5（方案形成）前，必须确认已完成以下文件：
- ✅ `exploration/idea-log.md`（阶段1）
- ✅ `literature/` 三个输出文件（阶段3）
- ✅ `exploration/optimization-notes.md`（阶段4）⭐ **关键：必须有**

**处理逻辑**：
- 如果缺少 `optimization-notes.md` → 提示先完成阶段4
- 如果用户要求查看文献对话结果 → 展示摘要后再次询问
- 只有完成阶段4后，才允许进入阶段5

**更新 project.json**：

如果检测到新完成的阶段，应同步更新 project.json：

1. **读取现有** project.json
2. **更新字段**：
   - `current_phase`：当前阶段
   - `completed_stages`：已完成的阶段列表
   - `stages`：各阶段完成状态（布尔值）
     - `idea_capture`
     - `literature_search`
     - `literature_dialogue`
     - `optimization`
     - `proposal_formation`
3. **写回** project.json

---

## 示例场景

### 场景1：用户完成文献对话后返回

**检测**：
```
✅ exploration/idea-log.md 存在
✅ literature/conversation-position.md 存在
✅ literature/literature-matrix.md 存在
✅ literature/methodology-landscape.md 存在
✅ literature/research-gap.md 存在
✅ literature/theoretical-framework.md 存在
```

**判断**：
- 当前阶段：阶段3完成（literature_dialogue）
- 下一步：阶段4a（验证性圆桌）

**AI 响应**：
```
【检测到已完成阶段3：文献对话】
✓ 文献矩阵：literature-matrix.md (87KB, 54篇文献)
✓ 研究空白：research-gap.md (75KB)
✓ 对话位置：conversation-position.md (63KB)

【下一步：阶段4a - 验证性圆桌】
基于文献对话结果，从 literature/ 6个文件中提取攻击向量，
邀请相关研究方向的专家（已阅读文献综述）进行压力测试。

阶段4完整流程：
  4a. 验证性圆桌 → 4b. 攻核验证 → 4c. 选题优化

是否现在开始验证性圆桌？
```

### 场景2：project.json 过期

**project.json 显示**：
```json
{
  "current_phase": "idea-capture",
  "stages": {
    "literature_dialogue": false
  }
}
```

**但文件系统显示**：
```
✅ literature/conversation-position.md 存在
✅ literature/literature-matrix.md 存在
✅ literature/methodology-landscape.md 存在
✅ literature/research-gap.md 存在
✅ literature/theoretical-framework.md 存在
```

**处理**：
- ✅ **以文件系统为准**
- ✅ 判断当前阶段：阶段3完成
- ✅ 更新 project.json 状态
- ✅ 进入阶段4

---

更多检测逻辑和实现细节，见 SKILL.md 主文件。
