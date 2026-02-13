# 项目状态检测详细说明

本文档提供 topic-explorer 项目状态检测的详细逻辑和实现方法。

---

## 核心原则

**以文件系统实际存在为准**，而非仅依赖 project.json 的状态字段。

project.json 的状态字段可能过期，但文件系统的文件是真实的证据。

---

## 检测逻辑（基于文件系统）

### 检测流程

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
   - 检查：`literature/literature-matrix.md`
   - 检查：`literature/research-gap.md`
   - 检查：`literature/conversation-position.md`
   - **三个文件都存在** → 标记为阶段3完成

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
   | 阶段1 | idea-capture 完成 | 阶段2或3 |
   | 阶段2 | literature-search 完成 | 阶段3 |
   | 阶段3 | literature-dialogue 完成 | **阶段4（选题优化）** |
   | 阶段4 | optimization 完成 | 阶段5 |
   | 阶段5 | proposal-formation 完成 | research-designer |

---

## 状态判断表

### 完整状态判断

| 已完成阶段 | 文件证据 | 当前阶段 | 下一步 |
|-----------|----------|----------|--------|
| 无 | - | 新选题 | 开始阶段1 |
| idea-capture | `exploration/idea-log.md` | 阶段1完成 | 阶段2或3 |
| literature-search | `planning/search-strategy-v{N}.md` | 阶段2完成 | 阶段3 |
| **literature-dialogue** | **3个文献输出** | **阶段3完成** | **阶段4（选题优化）** |
| optimization | `exploration/optimization-notes.md` | 阶段4完成 | 阶段5 |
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
- ✅ 同步 phases 字段

### Q2: 如何判断文献对话是否完成？

**三文件检查**：
```bash
# 方法1：检查三个核心文件是否存在
ls topics/{选题}/literature/{literature-matrix,research-gap,conversation-position}.md

# 方法2：统计文件数量
ls topics/{选题}/literature/*.md | wc -l
# 应该 ≥ 3（不含 windows/ 子目录）
```

**判断逻辑**：
- 如果三个文件都存在 → 文献对话完成
- 如果只有部分文件 → 文献对话未完成或失败

### Q3: windows/ 目录是什么？

**说明**：
- `windows/` 目录包含迭代的临时输出文件
- 文件命名格式：`iteration{序号}_{文件名}_{时间戳}.md`
- 这些是历史版本，不是当前有效输出

**有效输出判断**：
- 只检查 literature/ 根目录的三个文件
- 忽略 windows/ 子目录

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

**检测条件**：

当检测到以下情况时：
- ✅ 有文献对话输出（`literature/literature-matrix.md`, `literature/research-gap.md`, `literature/conversation-position.md`）
- ❌ 无选题优化文件（`exploration/optimization-notes.md`）

**应提示用户**：

```
【检测到文献对话已完成】

发现文件：
✓ literature/literature-matrix.md
✓ literature/research-gap.md
✓ literature/conversation-position.md

【建议下一步：阶段4 - 选题优化】

基于文献对话结果进行选题优化，通过协作式讨论确定最终的研究方向。

**评估维度**（四维度 Full Assessment）：
- 问题质量：是否清晰、具体、可研究？
- 创新性：是否填补空白或提供新视角？
- 可行性：数据、方法、资源是否可行？
- 理论价值：是否有理论或实践意义？

**交互模式**（A/B/C 三选项）：
- A. AI 建议主导：提供多个优化方案
- B. AI 分析主导：基于文献深度分析
- C. 用户主导：你提出方向，我批判评估

是否现在开始选题优化？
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
   - `completed_phases`：已完成的阶段列表
   - `phases`：各阶段完成状态（布尔值）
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
✅ literature/literature-matrix.md 存在
✅ literature/research-gap.md 存在
✅ literature/conversation-position.md 存在
```

**判断**：
- 当前阶段：阶段3完成（literature_dialogue）
- 下一步：阶段4（选题优化）

**AI 响应**：
```
【检测到已完成阶段3：文献对话】
✓ 文献矩阵：literature-matrix.md (87KB, 54篇文献)
✓ 研究空白：research-gap.md (75KB)
✓ 对话位置：conversation-position.md (63KB)

【下一步：阶段4 - 选题优化】
基于文献对话结果，进行选题优化...

是否现在开始选题优化？
```

### 场景2：project.json 过期

**project.json 显示**：
```json
{
  "current_phase": "idea-capture",
  "phases": {
    "literature_dialogue": false
  }
}
```

**但文件系统显示**：
```
✅ literature/literature-matrix.md 存在
✅ literature/research-gap.md 存在
✅ literature/conversation-position.md 存在
```

**处理**：
- ✅ **以文件系统为准**
- ✅ 判断当前阶段：阶段3完成
- ✅ 更新 project.json 状态
- ✅ 进入阶段4

---

更多检测逻辑和实现细节，见 SKILL.md 主文件。
