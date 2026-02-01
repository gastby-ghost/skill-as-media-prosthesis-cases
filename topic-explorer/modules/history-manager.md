# History Manager - `.growth/` 历史维护模块

## 概述

History Manager 负责初始化并维护 `.growth/` 文件夹结构，实现**三层历史维护机制**。

---

## 三层历史结构

```
.growth/
├── timeline.md          # 时间线记录（每次调用自动更新）
├── epochs/              # 时代划分（阶段完成时创建）
│   ├── epoch-001-exploration.md
│   ├── epoch-002-planning.md
│   └── ...
└── mutations/           # 变更记录（重要变更时创建）
    ├── mutation-001.md
    └── ...
```

---

## 核心功能

### 1. 初始化 `.growth/` 文件夹

```python
def initialize_growth_folder(topic_path: str) -> bool:
    """
    初始化 .growth/ 文件夹结构

    Args:
        topic_path: 选题目录路径

    Returns:
        bool: 是否成功初始化
    """
    growth_path = os.path.join(topic_path, '.growth')

    # 创建目录结构
    os.makedirs(growth_path, exist_ok=True)
    os.makedirs(os.path.join(growth_path, 'epochs'), exist_ok=True)
    os.makedirs(os.path.join(growth_path, 'mutations'), exist_ok=True)

    # 创建初始 timeline.md
    timeline_path = os.path.join(growth_path, 'timeline.md')
    if not os.path.exists(timeline_path):
        create_initial_timeline(timeline_path)

    # 更新 project.json
    update_project_json_for_growth(topic_path)

    return True
```

### 2. 时间线维护

```python
def add_timeline_event(
    topic_path: str,
    event: str,
    stage: str,
    description: str,
    related_files: list = None
) -> bool:
    """
    添加时间线记录

    Args:
        topic_path: 选题目录路径
        event: 事件名称（如"选题创建"、"检索方向生成"）
        stage: 所在阶段（exploration/planning/design/execution/output）
        description: 详细说明
        related_files: 关联文件列表（可选）

    Returns:
        bool: 是否成功添加
    """
    timeline_path = os.path.join(topic_path, '.growth', 'timeline.md')

    # 生成时间戳
    timestamp = datetime.now().isoformat()

    # 准备新记录
    new_record = f"| {timestamp} | {event} | {stage} | {description} | {', '.join(related_files or [])} |"

    # 追加到 timeline.md
    with open(timeline_path, 'a', encoding='utf-8') as f:
        f.write(new_record + '\n')

    return True
```

### 3. 时代划分管理

```python
def create_epoch(
    topic_path: str,
    epoch_number: int,
    stage: str,
    time_range: tuple,
    trigger_event: str,
    objectives: list,
    outputs: list,
    key_decisions: list,
    next_steps: str
) -> bool:
    """
    创建 epoch 记录

    Args:
        topic_path: 选题目录路径
        epoch_number: epoch 编号（1, 2, 3...）
        stage: 阶段名称（exploration/planning/design/execution/output）
        time_range: (start_date, end_date)
        trigger_event: 触发事件
        objectives: 阶段目标列表
        outputs: 主要产出列表
        key_decisions: 关键决策列表
        next_steps: 下一步说明

    Returns:
        bool: 是否成功创建
    """
    epoch_filename = f"epoch-{epoch_number:03d}-{stage}.md"
    epoch_path = os.path.join(topic_path, '.growth', 'epochs', epoch_filename)

    # 从模板创建
    template_path = get_template_path('epoch-template.md.template')
    content = read_template(template_path)

    # 填充内容
    content = content.replace('{{EPOCH_NUMBER}}', str(epoch_number))
    content = content.replace('{{STAGE}}', stage)
    content = content.replace('{{TIME_RANGE}}', f"{time_range[0]} ~ {time_range[1]}")
    content = content.replace('{{TRIGGER_EVENT}}', trigger_event)
    content = content.replace('{{OBJECTIVES}}', '\n'.join(f"- {obj}" for obj in objectives))
    content = content.replace('{{OUTPUTS}}', '\n'.join(f"- {out}" for out in outputs))
    content = content.replace('{{KEY_DECISIONS}}', '\n'.join(f"{i+1}. {dec}" for i, dec in enumerate(key_decisions)))
    content = content.replace('{{NEXT_STEPS}}', next_steps)

    # 写入文件
    with open(epoch_path, 'w', encoding='utf-8') as f:
        f.write(content)

    # 更新 project.json
    update_project_json_epoch(topic_path, epoch_number, epoch_filename)

    return True
```

### 4. 变更记录管理

```python
def create_mutation(
    topic_path: str,
    mutation_number: int,
    mutation_type: str,
    old_content: dict,
    new_content: dict,
    reason: str,
    impact_analysis: dict,
    related_mutations: dict = None
) -> bool:
    """
    创建 mutation 记录

    Args:
        topic_path: 选题目录路径
        mutation_number: mutation 编号（1, 2, 3...）
        mutation_type: 变更类型（研究问题调整/研究转向/研究设计调整等）
        old_content: 修改前的内容
        new_content: 修改后的内容
        reason: 修改理由
        impact_analysis: 影响分析（影响文件、影响阶段、需要重新做什么）
        related_mutations: 关联的 mutation（parent, children）

    Returns:
        bool: 是否成功创建
    """
    mutation_filename = f"mutation-{mutation_number:03d}.md"
    mutation_path = os.path.join(topic_path, '.growth', 'mutations', mutation_filename)

    # 从模板创建
    template_path = get_template_path('mutation-template.md.template')
    content = read_template(template_path)

    # 填充内容
    content = content.replace('{{MUTATION_NUMBER}}', str(mutation_number))
    content = content.replace('{{TIMESTAMP}}', datetime.now().isoformat())
    content = content.replace('{{TYPE}}', mutation_type)
    content = content.replace('{{OLD_CONTENT}}', format_content(old_content))
    content = content.replace('{{NEW_CONTENT}}', format_content(new_content))
    content = content.replace('{{REASON}}', reason)
    content = content.replace('{{IMPACT_ANALYSIS}}', format_impact(impact_analysis))
    content = content.replace('{{RELATED_MUTATIONS}}', format_related_mutations(related_mutations))

    # 写入文件
    with open(mutation_path, 'w', encoding='utf-8') as f:
        f.write(content)

    # 更新 project.json
    update_project_json_mutation(topic_path, mutation_number, mutation_filename)

    return True
```

---

## 使用流程

### 场景 1：首次调用 topic-explorer

```python
# 检测是否为新选题
if is_new_topic(topic_path):
    # 初始化 .growth/ 文件夹
    initialize_growth_folder(topic_path)

    # 添加初始时间线记录
    add_timeline_event(
        topic_path=topic_path,
        event="选题创建",
        stage="exploration",
        description="从模糊idea出发",
        related_files=["exploration/idea-log.md"]
    )
```

### 场景 2：完成一个阶段

```python
# 阶段完成时创建 epoch
create_epoch(
    topic_path=topic_path,
    epoch_number=1,
    stage="exploration",
    time_range=("2026-01-31", "2026-02-05"),
    trigger_event="用户输入'技术媒介与认知能力'",
    objectives=[
        "提炼可操作的研究问题"
    ],
    outputs=[
        "idea-log.md",
        "research-proposal.md (v1.0)"
    ],
    key_decisions=[
        "从模糊idea聚焦到'数字媒介对深度阅读的影响'",
        "确定采用人文学科研究路径"
    ],
    next_steps="进入 planning 阶段，生成检索方向"
)

# 更新时间线
add_timeline_event(
    topic_path=topic_path,
    event="阶段完成",
    stage="exploration",
    description="选题探索阶段完成",
    related_files=["exploration/research-proposal.md"]
)
```

### 场景 3：重要变更时

```python
# 研究问题调整时创建 mutation
create_mutation(
    topic_path=topic_path,
    mutation_number=1,
    mutation_type="研究问题调整",
    old_content={
        "research_question": "技术媒介对认知能力的影响"
    },
    new_content={
        "research_question": "数字媒介使用类型对深度阅读能力的差异化影响"
    },
    reason="初步数据显示：使用时长与深度阅读能力呈正相关，与假设相反",
    impact_analysis={
        "affected_files": ["research-proposal.md", "research-plan.md"],
        "affected_stages": ["design/", "execution/"],
        "need_redo": ["收集数据", "检验假设"]
    },
    related_mutations={
        "parent": "mutation-000 (初始版本)",
        "children": ["mutation-002 (研究设计调整)"]
    }
)

# 更新时间线
add_timeline_event(
    topic_path=topic_path,
    event="研究问题调整",
    stage="execution",
    description="基于初步数据修订研究问题",
    related_files=["exploration/research-proposal.md", "design/research-plan.md"]
)
```

---

## project.json 更新

### 新增字段

```json
{
  "current_stage": "exploration",
  "current_epoch": 1,
  "current_mutation": 0,
  "growth_initialized": true,

  "growth": {
    "timeline_entries": 1,
    "epochs_created": ["epoch-001-exploration"],
    "mutations_created": [],
    "last_mutation_number": 0
  }
}
```

### 更新函数

```python
def update_project_json_for_growth(topic_path: str):
    """初始化 project.json 的 growth 相关字段"""
    project_json_path = os.path.join(topic_path, 'project.json')

    with open(project_json_path, 'r', encoding='utf-8') as f:
        project = json.load(f)

    project['growth_initialized'] = True
    project['current_epoch'] = 0
    project['current_mutation'] = 0
    project['growth'] = {
        'timeline_entries': 0,
        'epochs_created': [],
        'mutations_created': [],
        'last_mutation_number': 0
    }

    with open(project_json_path, 'w', encoding='utf-8') as f:
        json.dump(project, f, indent=2, ensure_ascii=False)

def update_project_json_epoch(topic_path: str, epoch_number: int, epoch_filename: str):
    """更新 project.json 的 epoch 相关字段"""
    project_json_path = os.path.join(topic_path, 'project.json')

    with open(project_json_path, 'r', encoding='utf-8') as f:
        project = json.load(f)

    project['current_epoch'] = epoch_number
    project['growth']['epochs_created'].append(epoch_filename)

    with open(project_json_path, 'w', encoding='utf-8') as f:
        json.dump(project, f, indent=2, ensure_ascii=False)

def update_project_json_mutation(topic_path: str, mutation_number: int, mutation_filename: str):
    """更新 project.json 的 mutation 相关字段"""
    project_json_path = os.path.join(topic_path, 'project.json')

    with open(project_json_path, 'r', encoding='utf-8') as f:
        project = json.load(f)

    project['current_mutation'] = mutation_number
    project['growth']['mutations_created'].append(mutation_filename)
    project['growth']['last_mutation_number'] = mutation_number

    with open(project_json_path, 'w', encoding='utf-8') as f:
        json.dump(project, f, indent=2, ensure_ascii=False)
```

---

## 模板文件

详见：`templates/timeline.md.template`、`templates/epoch-template.md.template`、`templates/mutation-template.md.template`

---

## 注意事项

### 1. 初始化时机

- ✅ 首次调用 topic-explorer 时自动初始化
- ✅ 检测到 `.growth/` 文件夹不存在时创建

### 2. 更新时机

- **timeline.md**：每次 skill 调用完成时
- **epochs/**：阶段完成时
- **mutations/**：重要变更时

### 3. 编号规则

- **epoch 编号**：001, 002, 003...（三位数字，前导零）
- **mutation 编号**：001, 002, 003...（三位数字，前导零）

### 4. 文件命名

- **epoch**：`epoch-{编号}-{阶段}.md`
  - 示例：`epoch-001-exploration.md`
- **mutation**：`mutation-{编号}.md`
  - 示例：`mutation-001.md`

---

## 相关文档

- **SKILL.md**: "`.growth/` 历史维护机制"章节
- **structure.md**: 6.4 .growth/ 文件夹详细说明
- **context-loader.md**: 上下文加载模块
- **templates/**: 模板文件
