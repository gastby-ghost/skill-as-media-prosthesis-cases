# Context Loader - 上下文加载模块

## 概述

Context Loader 是 Topic Explorer 的核心机制，负责**自动按优先级加载项目上下文**，实现完整项目状态感知。

---

## 核心功能

### 1. 项目状态检测

```python
def detect_project_state(topic_path: str) -> dict:
    """
    自动检测项目状态

    Args:
        topic_path: 选题目录路径

    Returns:
        dict: {
            'is_new': bool,           # 是否为新选题
            'current_stage': str,     # 当前所处阶段 (exploration/planning/design/execution/output)
            'existing_files': list,   # 已存在的文件（按优先级）
            'missing_files': list,    # 缺失的文件
            'optimization_focus': str # 建议的优化重点
        }
    """
    project_json = load_project_json(topic_path)

    # 检测阶段
    current_stage = detect_current_stage(topic_path)

    # 检测文件存在性
    existing_files = []
    missing_files = []

    for file_info in PRIORITY_FILES:
        file_path = os.path.join(topic_path, file_info['path'])
        if os.path.exists(file_path):
            existing_files.append(file_info)
        else:
            missing_files.append(file_info)

    return {
        'is_new': len(existing_files) == 0,
        'current_stage': current_stage,
        'existing_files': existing_files,
        'missing_files': missing_files,
        'optimization_focus': determine_optimization_focus(current_stage, existing_files)
    }
```

### 2. 按优先级加载上下文

```python
def load_project_context(topic_path: str, current_stage: str = None) -> dict:
    """
    按优先级加载项目上下文

    Args:
        topic_path: 选题目录路径
        current_stage: 当前所处阶段（可选，如不指定则自动检测）

    Returns:
        dict: {
            'stage': str,              # 自动识别项目所处阶段
            'files': {...},            # 9种文件内容
            'metadata': {...},         # project.json 等元数据
            'summary': str             # 上下文摘要
        }
    """
    # 9种文件优先级定义
    PRIORITY_FILES = [
        {'priority': 1, 'path': 'exploration/research-proposal.md', 'name': 'research_proposal'},
        {'priority': 2, 'path': 'exploration/idea-log.md', 'name': 'idea_log'},
        {'priority': 3, 'path': 'planning/literature-matrix.md', 'name': 'literature_matrix'},
        {'priority': 4, 'path': 'planning/research-gap.md', 'name': 'research_gap'},
        {'priority': 5, 'path': 'design/research-plan.md', 'name': 'research_plan'},
        {'priority': 6, 'path': 'execution/iteration-history.md', 'name': 'iteration_history'},
        {'priority': 7, 'path': '.growth/timeline.md', 'name': 'timeline'},
        {'priority': 8, 'path': 'assets/material_cards/*.md', 'name': 'material_cards'},
        {'priority': 9, 'path': 'project.json', 'name': 'project_meta'}
    ]

    context = {
        'stage': current_stage or detect_current_stage(topic_path),
        'files': {},
        'metadata': {},
        'summary': ''
    }

    # 按优先级加载文件
    for file_info in PRIORITY_FILES:
        file_path = os.path.join(topic_path, file_info['path'])

        if os.path.exists(file_path):
            # 处理通配符（如 material_cards/*.md）
            if '*' in file_info['path']:
                context['files'][file_info['name']] = load_multiple_files(file_path)
            else:
                context['files'][file_info['name']] = read_file(file_path)

    # 生成上下文摘要
    context['summary'] = generate_context_summary(context)

    return context
```

### 3. 阶段感知加载策略

```python
def determine_optimization_focus(current_stage: str, existing_files: list) -> str:
    """
    根据项目所处阶段确定优化重点

    Args:
        current_stage: 当前阶段
        existing_files: 已存在的文件列表

    Returns:
        str: 建议的优化重点
    """
    stage_focus_map = {
        'exploration': {
            'focus': '选题聚焦、问题提炼',
            'key_files': ['idea-log.md', 'research-proposal.md'],
            'optimization_actions': [
                '细化研究问题',
                '明确研究边界',
                '提炼核心概念'
            ]
        },
        'planning': {
            'focus': '基于文献对话优化选题',
            'key_files': ['literature-matrix.md', 'research-gap.md'],
            'optimization_actions': [
                '基于研究空白调整选题',
                '明确学术对话位置',
                '优化研究创新点'
            ]
        },
        'design': {
            'focus': '研究设计可行性',
            'key_files': ['research-plan.md', 'literature-matrix.md'],
            'optimization_actions': [
                '验证方法论可行性',
                '检查数据可获得性',
                '优化研究设计'
            ]
        },
        'execution': {
            'focus': '基于初步结果调整选题',
            'key_files': ['iteration-history.md', 'analysis/*'],
            'optimization_actions': [
                '基于发现调整研究问题',
                '优化数据收集策略',
                '调整研究设计'
            ]
        },
        'output': {
            'focus': '整合研究成果',
            'key_files': ['arguments.yaml', '所有阶段产物'],
            'optimization_actions': [
                '整合研究发现',
                '构建论证链',
                '准备写作材料'
            ]
        }
    }

    return stage_focus_map.get(current_stage, {}).get('focus', '继续推进研究')
```

---

## 使用流程

### 步骤 1：调用 topic-explorer 时

```
用户：选题探索 [想法描述] 或 优化选题 [选题]
```

### 步骤 2：自动检测项目状态

```python
# 自动检测
state = detect_project_state(topic_path)

# 示例输出
{
    'is_new': False,
    'current_stage': 'planning',
    'existing_files': [
        {'priority': 1, 'path': 'exploration/research-proposal.md', ...},
        {'priority': 2, 'path': 'exploration/idea-log.md', ...}
    ],
    'missing_files': [
        {'priority': 3, 'path': 'planning/literature-matrix.md', ...}
    ],
    'optimization_focus': '基于文献对话优化选题'
}
```

### 步骤 3：按优先级加载上下文

```python
# 加载上下文
context = load_project_context(topic_path, state['current_stage'])

# 示例输出
{
    'stage': 'planning',
    'files': {
        'research_proposal': '...内容...',
        'idea_log': '...内容...'
    },
    'metadata': {
        'current_epoch': 1,
        'current_mutation': 0,
        ...
    },
    'summary': '项目处于 planning 阶段，已完成选题探索，当前需要...'
}
```

### 步骤 4：基于上下文执行优化

根据加载的上下文和检测到的项目状态，执行相应的优化流程。

---

## 上下文摘要生成

```python
def generate_context_summary(context: dict) -> str:
    """
    生成上下文摘要

    Args:
        context: 加载的上下文

    Returns:
        str: 上下文摘要
    """
    summary_parts = []

    # 项目阶段
    summary_parts.append(f"**项目阶段**：{context['stage']}")

    # 已有文件
    existing_files = [name for name, content in context['files'].items() if content]
    summary_parts.append(f"**已有文件**：{', '.join(existing_files)}")

    # 研究方案（如有）
    if context['files'].get('research_proposal'):
        proposal = context['files']['research_proposal']
        # 提取研究问题
        rq = extract_research_question(proposal)
        summary_parts.append(f"**研究问题**：{rq}")

    # 文献基础（如有）
    if context['files'].get('literature_matrix'):
        matrix = context['files']['literature_matrix']
        # 提取文献数量
        paper_count = extract_paper_count(matrix)
        summary_parts.append(f"**文献基础**：{paper_count} 篇")

    # 研究空白（如有）
    if context['files'].get('research_gap'):
        gap = context['files']['research_gap']
        # 提取核心空白
        core_gap = extract_core_gap(gap)
        summary_parts.append(f"**研究空白**：{core_gap}")

    # 素材卡片（如有）
    if context['files'].get('material_cards'):
        cards = context['files']['material_cards']
        card_count = len(cards)
        summary_parts.append(f"**素材卡片**：{card_count} 篇")

    return '\n'.join(summary_parts)
```

---

## 调用示例

### 示例 1：新选题

```python
# 输入
topic_path = "topics/技术媒介与认知能力/"

# 检测结果
{
    'is_new': True,
    'current_stage': None,
    'existing_files': [],
    'missing_files': [所有文件],
    'optimization_focus': '从零开始选题探索'
}

# 加载策略
# - 只加载 project.json（初始化）
# - 执行完整的五阶段流程
```

### 示例 2：选题处于 planning 阶段

```python
# 输入
topic_path = "topics/技术媒介与认知能力/"

# 检测结果
{
    'is_new': False,
    'current_stage': 'planning',
    'existing_files': [
        'research-proposal.md',
        'idea-log.md',
        'search-plan-v1.md'
    ],
    'missing_files': [
        'literature-matrix.md',
        'research-gap.md'
    ],
    'optimization_focus': '基于文献对话优化选题'
}

# 加载策略
# - 重点加载：research-proposal.md、idea-log.md
# - 加载：search-plan-v1.md（了解检索历史）
# - 执行模式：建议进行文献对话（调用 literature-dialogue）
```

### 示例 3：选题处于 execution 阶段

```python
# 输入
topic_path = "topics/技术媒介与认知能力/"

# 检测结果
{
    'is_new': False,
    'current_stage': 'execution',
    'existing_files': [
        所有前序阶段文件,
        'iteration-history.md',
        'analysis/partial_results.md'
    ],
    'missing_files': [],
    'optimization_focus': '基于初步结果调整选题'
}

# 加载策略
# - 重点加载：iteration-history.md、analysis/*
# - 加载：所有前序阶段产物
# - 执行模式：基于初步结果进行优化讨论
```

---

## 注意事项

### 1. 文件存在性检查

- ✅ 使用 `os.path.exists()` 检查文件是否存在
- ✅ 处理相对路径和绝对路径
- ✅ 处理通配符（如 `material_cards/*.md`）

### 2. 阶段检测逻辑

阶段检测基于目录文件的存在性：

```python
def detect_current_stage(topic_path: str) -> str:
    """
    检测当前所处阶段
    """
    if os.path.exists(os.path.join(topic_path, 'output/arguments.yaml')):
        return 'output'
    elif os.path.exists(os.path.join(topic_path, 'execution/')):
        return 'execution'
    elif os.path.exists(os.path.join(topic_path, 'design/')):
        return 'design'
    elif os.path.exists(os.path.join(topic_path, 'planning/')):
        return 'planning'
    elif os.path.exists(os.path.join(topic_path, 'exploration/')):
        return 'exploration'
    else:
        return None  # 新选题
```

### 3. 上下文摘要质量

- ✅ 提取关键信息（研究问题、文献数量、研究空白等）
- ✅ 保持摘要简洁（不超过 10 行）
- ✅ 突出优化重点

---

## 相关文档

- **SKILL.md**: "上下文加载规则"章节
- **structure.md**: 4.3.1 topic-explorer 详细说明
- **history-manager.md**: `.growth/` 历史维护模块
