# 项目状态检测详细说明

本文档提供 topic-explorer 项目状态检测的详细逻辑和实现方法。

---

## 核心原则

**以文件系统实际存在为准**，而非仅依赖 project.json 的状态字段。

project.json 的状态字段可能过期，但文件系统的文件是真实的证据。

---

## 检测逻辑（伪代码）

```python
def detect_project_state(topic_path: str) -> dict:
    """检测项目状态（基于文件系统）"""

    state = {
        "topic_path": topic_path,
        "has_project_json": False,
        "current_phase": "unknown",
        "completed_phases": [],
        "next_phase": None,
        "file_checks": {}
    }

    # 检查 project.json
    project_json_path = f"{topic_path}/project.json"
    if exists(project_json_path):
        state["has_project_json"] = True
        # 读取但不完全信任其状态字段
        project_json = load_json(project_json_path)

    # 检查各阶段文件（按优先级）

    # 阶段1：Idea捕获
    idea_log_path = f"{topic_path}/exploration/idea-log.md"
    if exists(idea_log_path):
        state["completed_phases"].append("idea_capture")
        state["file_checks"]["idea_log"] = True

    # 阶段2：检索方向
    search_plan_path = f"{topic_path}/planning/search-plan-v1.md"
    if exists(search_plan_path):
        state["completed_phases"].append("literature_search")
        state["file_checks"]["search_plan"] = True
        # 检查是否有更高版本
        for v in range(2, 10):
            if exists(f"{topic_path}/planning/search-plan-v{v}.md"):
                state["latest_search_plan"] = v

    # 阶段3：文献对话（关键检查）
    literature_dir = f"{topic_path}/literature/"
    lit_matrix = f"{literature_dir}literature-matrix.md"
    lit_gap = f"{literature_dir}research-gap.md"
    lit_position = f"{literature_dir}conversation-position.md"

    if exists(lit_matrix) and exists(lit_gap) and exists(lit_position):
        state["completed_phases"].append("literature_dialogue")
        state["file_checks"]["literature_dialogue"] = True
        state["file_checks"]["literature_matrix"] = True
        state["file_checks"]["research_gap"] = True
        state["file_checks"]["conversation_position"] = True

    # 阶段4：选题优化
    optimization_path = f"{topic_path}/exploration/optimization-notes.md"
    if exists(optimization_path):
        state["completed_phases"].append("optimization")
        state["file_checks"]["optimization_notes"] = True

    # 阶段5：方案形成
    proposal_path = f"{topic_path}/exploration/research-proposal.md"
    if exists(proposal_path):
        state["completed_phases"].append("proposal_formation")
        state["file_checks"]["research_proposal"] = True

    # 判断当前阶段
    if "proposal_formation" in state["completed_phases"]:
        state["current_phase"] = "proposal_completed"
        state["next_phase"] = "research_design"  # 进入 research-designer
    elif "optimization" in state["completed_phases"]:
        state["current_phase"] = "optimization"
        state["next_phase"] = "proposal_formation"
    elif "literature_dialogue" in state["completed_phases"]:
        state["current_phase"] = "literature_dialogue_completed"
        state["next_phase"] = "optimization"
    elif "literature_search" in state["completed_phases"]:
        state["current_phase"] = "literature_search_completed"
        state["next_phase"] = "literature_dialogue"
    elif "idea_capture" in state["completed_phases"]:
        state["current_phase"] = "idea_capture_completed"
        state["next_phase"] = "literature_search_or_dialogue"
    else:
        state["current_phase"] = "new"
        state["next_phase"] = "start_exploration"

    return state
```

---

## 状态判断表

### 完整状态判断

| 已完成阶段 | 文件证据 | 当前阶段 | 下一步 |
|-----------|----------|----------|--------|
| 无 | - | 新选题 | 开始阶段1 |
| idea-capture | `idea-log.md` | 阶段1完成 | 阶段2或3 |
| literature-search | `planning/search-plan-v{N}.md` | 阶段2完成 | 阶段3 |
| **literature-dialogue** | **3个文献输出** | **阶段3完成** | **阶段4（选题优化）** |
| optimization | `optimization-notes.md` | 阶段4完成 | 阶段5 |
| proposal-formation | `research-proposal.md` | 阶段5完成 | research-designer |

### 特殊情况：跳过阶段2

如果用户已有素材库（materials/），可以直接进入阶段3（文献对话），无需阶段2（检索方向）：

**判断条件**：
- ✅ 有 `idea-log.md`（阶段1完成）
- ✅ 有 `materials/` 目录且包含文献
- ❌ 无 `planning/search-plan-v{N}.md`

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

### 更新 project.json

如果检测到新完成的阶段，应更新 project.json：

```python
def update_project_json(topic_path: str, state: dict):
    """根据检测状态更新 project.json"""
    project_json_path = f"{topic_path}/project.json"

    # 读取现有
    with open(project_json_path) as f:
        project_json = json.load(f)

    # 更新字段
    project_json["current_phase"] = state["current_phase"]
    project_json["completed_phases"] = state["completed_phases"]
    project_json["phases"] = {
        "idea_capture": "idea_capture" in state["completed_phases"],
        "literature_search": "literature_search" in state["completed_phases"],
        "literature_dialogue": "literature_dialogue" in state["completed_phases"],
        "optimization": "optimization" in state["completed_phases"],
        "proposal_formation": "proposal_formation" in state["completed_phases"],
    }

    # 写回
    with open(project_json_path, 'w') as f:
        json.dump(project_json, f, indent=2, ensure_ascii=False)
```

---

## 示例场景

### 场景1：用户完成文献对话后返回

**检测**：
```
✅ idea-log.md 存在
✅ literature-matrix.md 存在
✅ research-gap.md 存在
✅ conversation-position.md 存在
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
