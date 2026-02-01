# Skill 协作指南

## 概述

Topic Explorer 采用**调用协作**的设计模式，专注于选题讨论与优化的核心功能，将检索规划和文献对话等功能委托给专门 skills。

---

## 上下文传递机制

### 调用前：上下文准备

Topic Explorer 在调用其他 skills 前，会自动准备完整的上下文信息。

**上下文加载规则**（详见 SKILL.md "上下文加载规则"章节）：

```python
def prepare_context_for_skill_call(topic_path: str, target_skill: str) -> dict:
    """
    为 skill 调用准备上下文

    Args:
        topic_path: 选题目录路径
        target_skill: 目标 skill 名称

    Returns:
        dict: 准备好的上下文
    """
    # 按优先级加载上下文
    context = load_project_context(topic_path)

    # 根据目标 skill 筛选相关上下文
    if target_skill == 'search-planner':
        return {
            '选题标题': context['files'].get('research_proposal', {}).get('title'),
            '研究问题': context['files'].get('research_proposal', {}).get('research_question'),
            '关键词': context['files'].get('idea_log', {}).get('keywords'),
            '历史检索': get_search_history(context['files']),
            '研究空白': context['files'].get('research_gap'),
            '素材卡片数量': len(context['files'].get('material_cards', [])),
        }
    elif target_skill == 'literature-dialogue':
        return {
            '研究问题': context['files'].get('research_proposal', {}).get('research_question'),
            '素材卡片路径': os.path.join(topic_path, 'assets/material_cards/*.md'),
            '素材卡片数量': len(context['files'].get('material_cards', [])),
            '研究空白': context['files'].get('research_gap'),
            '当前阶段': context['stage'],
        }
    elif target_skill == 'reference-library':
        return {
            '项目类型': '研究项目',
            '上下文文件': [
                os.path.join(topic_path, 'exploration/research-proposal.md'),
                os.path.join(topic_path, 'exploration/idea-log.md'),
            ],
            '输出目录': os.path.join(topic_path, 'assets/'),
        }
```

### 调用后：验证与更新

Topic Explorer 在 skill 调用完成后，会验证输出并更新项目状态。

**验证清单**：
- [ ] 预期的输出文件已生成
- [ ] 输出文件格式正确（YAML front matter）
- [ ] 输出内容完整（非空、无缺失字段）
- [ ] 更新 `project.json`
- [ ] 添加 `.growth/timeline.md` 记录

---

## 协作架构

```
┌─────────────────────────────────────────────────────────────┐
│                     Topic Explorer                          │
│                   (选题协调器)                              │
└─────────────────────────────────────────────────────────────┘
         │                                    │
         │ 调用                               │ 调用
         ↓                                    ↓
┌──────────────────┐              ┌─────────────────────┐
│  search-planner  │              │ literature-dialogue │
│  (检索规划)       │              │ (文献对话)           │
└──────────────────┘              └─────────────────────┘
         │                                    │
         │                                    │ 调用
         ↓                                    ↓
┌──────────────────┐              ┌─────────────────────┐
│ 用户手动检索      │              │ reference-library   │
│                  │              │ (素材库)             │
└──────────────────┘              └─────────────────────┘
```

---

## 阶段 3: 文献整理与对话 (调用 literature-dialogue)

### 何时调用

- 用户触发: `文献对话 [选题]`
- 素材库建立后（≥3 篇素材卡片），自动建议

### 调用前准备

**素材卡片验证逻辑**：

```python
def validate_material_cards_for_literature_dialogue(topic_path: str) -> dict:
    """
    验证素材卡片是否满足 literature-dialogue 调用条件

    Returns:
        dict: 验证结果
    """
    material_cards_path = os.path.join(topic_path, 'assets/material_cards/')

    validation = {
        'cards_exist': os.path.exists(material_cards_path),
        'card_count': 0,
        'minimum_met': False,
        'cards_summary': [],
    }

    if validation['cards_exist']:
        cards = glob.glob(os.path.join(material_cards_path, '*.md'))
        validation['card_count'] = len(cards)
        validation['minimum_met'] = len(cards) >= 3

        # 生成素材卡片摘要
        for card_path in cards[:5]:  # 最多摘要前5篇
            card_content = read_file(card_path)
            validation['cards_summary'].append({
                'file': os.path.basename(card_path),
                'title': extract_title(card_content),
                'authors': extract_authors(card_content),
                'year': extract_year(card_content),
            })

    return validation
```

**标准化的调用参数格式**：

```python
def prepare_literature_dialogue_call(topic_path: str) -> dict:
    """
    为 literature-dialogue 调用准备完整上下文

    Returns:
        dict: 标准化调用参数
    """
    # 验证素材卡片
    validation = validate_material_cards_for_literature_dialogue(topic_path)

    if not validation['minimum_met']:
        raise ValueError(f"素材卡片不足（需要≥3篇，当前{validation['card_count']}篇）")

    # 加载项目上下文
    context = load_project_context(topic_path)

    return {
        # 基础信息
        'topic_id': os.path.basename(topic_path),
        'current_stage': context['stage'],

        # 研究问题
        'research_question': extract_rq(context['files'].get('research_proposal') or
                                           context['files'].get('idea_log')),

        # 素材卡片
        'material_cards': {
            'path': os.path.join(topic_path, 'assets/material_cards/*.md'),
            'count': validation['card_count'],
            'summary': validation['cards_summary'],
        },

        # 已有文献对话（如有）
        'existing_literature_dialogue': {
            'literature_matrix_exists': os.path.exists(os.path.join(topic_path, 'planning/literature-matrix.md')),
            'research_gap_exists': os.path.exists(os.path.join(topic_path, 'planning/research-gap.md')),
        },

        # 输出配置
        'output_path': os.path.join(topic_path, 'planning/'),
    }
```

**验证清单（调用前）**：
- [ ] 素材卡片 ≥ 3 篇
- [ ] 研究问题已明确
- [ ] `planning/` 目录已创建
- [ ] `.growth/timeline.md` 已初始化

### 调用后验证

```python
def verify_literature_dialogue_output(topic_path: str) -> dict:
    """
    验证 literature-dialogue 输出

    Returns:
        dict: 验证结果
    """
    expected_files = [
        'planning/literature-matrix.md',
        'planning/research-gap.md',
        'planning/conversation-position.md'
    ]

    verification = {
        'all_files_created': True,
        'files': {},
        'research_gap_identified': False,
    }

    for file_path in expected_files:
        full_path = os.path.join(topic_path, file_path)
        exists = os.path.exists(full_path)
        verification['files'][file_path] = {
            'exists': exists,
            'format_valid': exists and validate_yaml_frontmatter(full_path),
        }
        verification['all_files_created'] = verification['all_files_created'] and exists

    # 验证研究空白是否识别
    if verification['files']['planning/research-gap.md']['exists']:
        gap_content = read_file(os.path.join(topic_path, 'planning/research-gap.md'))
        verification['research_gap_identified'] = '研究空白' in gap_content or 'Research Gap' in gap_content

    # 更新 project.json
    if verification['all_files_created']:
        update_project_json_literature_dialogue(topic_path)

        # 添加 timeline 记录
        add_timeline_event(
            topic_path=topic_path,
            event="文献对话完成",
            stage="planning",
            description=f"发现 {count_if(verification['research_gap_identified'], 1, 0)} 个研究空白",
            related_files=list(expected_files)
        )

        # 检查是否需要创建 epoch-002
        if should_create_epoch(topic_path):
            create_epoch(
                topic_path=topic_path,
                epoch_number=2,
                stage="planning",
                time_range=(get_epoch_start(topic_path, 1), datetime.now()),
                trigger_event="文献对话完成",
                objectives=["与文献进行批判性对话", "发现研究空白", "定位学术对话位置"],
                outputs=expected_files,
                key_decisions=get_key_decisions(topic_path),
                next_steps="进入 design 阶段，基于研究空白优化研究设计"
            )

    return verification
```

### 输入输出

**输入** (topic-explorer 提供):
- 素材卡片（来自 reference-library）
- 研究问题
- 标准化调用参数（见上方）

**输出** (literature-dialogue 生成):
- `planning/literature-matrix.md` - 文献整理矩阵
- `planning/research-gap.md` - 研究空白分析
- `planning/conversation-position.md` - 对话位置定位

**接口格式**: 详见 `../literature-dialogue/SKILL.md`

---

## 素材库集成 (调用 reference-library)

### 何时调用

- 用户触发: `导入文献 [项目路径]`
- 检索计划生成后，建议用户导入文献
- 选题优化时需要更多文献支持

### 调用前准备

**路径参数方式**：

```python
def prepare_reference_library_call(topic_path: str) -> dict:
    """
    为 reference-library 调用准备完整上下文

    Args:
        topic_path: 选题目录路径（自动检测项目类型）

    Returns:
        dict: 标准化调用参数
    """
    return {
        # 项目类型（自动检测）
        'project_type': '研究项目',  # 通过路径前缀自动检测

        # 上下文文件
        'context_files': [
            {
                'path': os.path.join(topic_path, 'exploration/research-proposal.md'),
                'purpose': '用于相关性筛选（研究方案）',
            },
            {
                'path': os.path.join(topic_path, 'exploration/idea-log.md'),
                'purpose': '用于关键词提取（选题想法）',
            },
        ],

        # 输出配置
        'output_directory': os.path.join(topic_path, 'assets/'),

        # 素材筛选标准
        'selection_criteria': {
            'relevance_threshold': 0.7,  # 相关性阈值
            'max_cards': 50,  # 最大卡片数量
        },
    }
```

**验证清单（调用前）**：
- [ ] 选题路径存在
- [ ] `exploration/idea-log.md` 存在或 `exploration/research-proposal.md` 存在
- [ ] `assets/` 目录已创建

### 调用后验证

```python
def verify_reference_library_output(topic_path: str) -> dict:
    """
    验证 reference-library 输出

    Returns:
        dict: 验证结果
    """
    verification = {
        'material_cards_created': False,
        'symbolic_links_created': False,
        'card_count': 0,
    }

    # 验证素材卡片
    material_cards_path = os.path.join(topic_path, 'assets/material_cards/')
    if os.path.exists(material_cards_path):
        cards = glob.glob(os.path.join(material_cards_path, '*.md'))
        verification['material_cards_created'] = len(cards) > 0
        verification['card_count'] = len(cards)

    # 验证符号链接
    materials_path = os.path.join(topic_path, 'assets/materials/')
    if os.path.exists(materials_path):
        links = [f for f in os.listdir(materials_path) if os.path.islink(os.path.join(materials_path, f))]
        verification['symbolic_links_created'] = len(links) > 0

    # 更新 project.json
    if verification['material_cards_created']:
        update_project_json_reference_library(topic_path, verification['card_count'])

        # 添加 timeline 记录
        add_timeline_event(
            topic_path=topic_path,
            event="素材库导入",
            stage="planning",
            description=f"导入 {verification['card_count']} 篇素材",
            related_files=["assets/material_cards/"]
        )

    return verification
```

### 输入输出

**输入** (用户提供):
- 文献路径（通过路径参数自动检测项目类型）

**输出** (reference-library 生成):
- `assets/material_cards/` - 素材卡片
- `assets/materials/` - 符号链接 → `material/`

**接口格式**: 详见 `../reference-library/SKILL.md`

---

## 阶段 2: 检索方向生成 (调用 search-planner)

### 何时调用

- 用户触发: `检索方向 [主题]`
- 阶段 1 完成后，用户选择"生成检索方向"

### 调用前准备

**标准化的调用参数格式**：

```python
def prepare_search_planner_call(topic_path: str) -> dict:
    """
    为 search-planner 调用准备完整上下文

    Returns:
        dict: 标准化调用参数
    """
    # 加载项目上下文
    context = load_project_context(topic_path)

    return {
        # 基础信息
        'topic_id': os.path.basename(topic_path),
        'current_stage': context['stage'],

        # 研究方案信息（如有）
        'research_proposal': {
            'title': extract_title(context['files'].get('research_proposal')),
            'research_question': extract_rq(context['files'].get('research_proposal')),
            'keywords': extract_keywords(context['files'].get('idea_log')),
        },

        # 历史检索记录
        'search_history': {
            'previous_versions': get_search_plan_versions(topic_path),
            'latest_version': get_latest_search_plan(topic_path),
        },

        # 研究空白（如有）
        'research_gap': extract_gap(context['files'].get('research_gap')),

        # 素材情况
        'material_cards_count': len(context['files'].get('material_cards', [])),

        # 输出配置
        'output_path': os.path.join(topic_path, 'planning/'),
        'next_version_number': determine_next_version(topic_path),
    }
```

**验证清单（调用前）**：
- [ ] `idea-log.md` 存在或 `research-proposal.md` 存在
- [ ] 关键词或研究问题已提取
- [ ] `planning/` 目录已创建
- [ ] `.growth/timeline.md` 已初始化

### 调用方式

```bash
# 用户触发
用户: 检索方向 [主题]

# topic-explorer 自动调用
topic-explorer: 正在调用 search-planner skill...
search-planner: [基于完整上下文生成 search-plan-v{N}.md]
```

### 调用后验证

```python
def verify_search_planner_output(topic_path: str, expected_version: int) -> dict:
    """
    验证 search-planner 输出

    Returns:
        dict: 验证结果
    """
    expected_file = os.path.join(topic_path, f'planning/search-plan-v{expected_version}.md')

    verification = {
        'file_created': os.path.exists(expected_file),
        'format_valid': False,
        'content_complete': False,
    }

    if verification['file_created']:
        # 验证 YAML front matter
        verification['format_valid'] = validate_yaml_frontmatter(expected_file)

        # 验证内容完整性
        content = read_file(expected_file)
        verification['content_complete'] = all([
            '关键词' in content or 'keywords' in content,
            '检索式' in content or 'search_queries' in content,
            '数据库' in content or 'databases' in content,
        ])

        # 更新 project.json
        if verification['format_valid'] and verification['content_complete']:
            update_project_json_search_plan(topic_path, expected_version)

            # 添加 timeline 记录
            add_timeline_event(
                topic_path=topic_path,
                event=f"检索方向生成 (v{expected_version})",
                stage="planning",
                description=f"调用 search-planner 生成 {expected_file}",
                related_files=[f"planning/search-plan-v{expected_version}.md"]
            )

    return verification
```

### 输入输出

**输入** (topic-explorer 提供):
- 完整的项目上下文（按优先级加载的9种文件）
- 标准化调用参数（见上方）

**输出** (search-planner 生成):
- `planning/search-plan-v{N}.md` - 检索计划（版本管理）

**接口格式**: 详见 `../search-planner/SKILL.md`

### 用户消息示例

```
✓ 已完成 Idea 捕获 (阶段 1)

下一步: 生成检索方向

正在调用 search-planner skill...
─────────────────────────────

[search-planner 接管]
✓ 已生成检索计划 (search-plan.md)

建议的检索方向:
- 理论维度: 媒介环境学、技术哲学
- 方法维度: 问卷调查、文本分析
- 实证维度: 近5年实证研究

─────────────────────────────

[topic-explorer 接管]
✓ 阶段 2 完成

建议下一步:
A. 根据检索计划手动检索文献
B. 先导入已有文献 (导入文献 [path])
```

---

## 阶段 3: 文献整理与对话

### 何时调用

- 用户触发: `文献对话 [选题]`
- 用户触发: `文献分析 [主题]`
- 用户触发: `研究空白 [选题]`
- 用户触发: `对话位置 [选题]`
- 素材库建立后，自动建议

### 调用方式

**步骤 1: 验证输入**

```python
# 检查素材库
if not exists("assets/material_cards/"):
    return "❌ 未找到素材卡片，请先建立素材库:\n  导入文献 [path]"

# 检查素材卡片数量
card_count = count_files("assets/material_cards/*.md")
if card_count < 3:
    return f"⚠️ 素材卡片较少 ({card_count} 篇)，建议先导入更多文献"

# 检查研究问题
if not exists("idea-log.md"):
    return "❌ 未找到 idea-log.md，请先完成 Idea 捕获 (阶段 1)"
```

**步骤 2: 调用 literature-dialogue**

```bash
# topic-explorer 自动切换到 literature-dialogue skill
"正在调用 literature-dialogue skill..."
```

**步骤 3: 验证输出**

```python
# 验证三个输出文件
required_files = [
    "literature-matrix.md",
    "research-gap.md",
    "conversation-position.md"
]

for file in required_files:
    if not exists(file):
        return f"❌ literature-dialogue 未能生成 {file}"
    if not validate_yaml_frontmatter(file):
        return f"❌ {file} 格式错误"
```

**步骤 4: 更新 project.json**

```json
{
  "stage": 3,
  "status": "completed",
  "output_files": [
    "literature-matrix.md",
    "research-gap.md",
    "conversation-position.md"
  ],
  "generated_by": "literature-dialogue",
  "source_material_cards": 15
}
```

### 输入输出

**输入** (topic-explorer 提供):
- `assets/material_cards/` - 素材卡片 (来自 reference-library)
- `idea-log.md` - 研究问题 (可选)

**输出** (literature-dialogue 生成):
- `literature-matrix.md` - 文献整理矩阵
- `research-gap.md` - 研究空白分析
- `conversation-position.md` - 对话位置定位

**接口格式**: 详见 `../literature-dialogue/SKILL.md`

### 用户消息示例

```
✓ 素材库已建立 (15 篇文献)

下一步: 与文献对话，发现研究空白

正在调用 literature-dialogue skill...
─────────────────────────────

[literature-dialogue 接管]
✓ 已生成文献整理矩阵 (literature-matrix.md)
✓ 已识别研究空白 (research-gap.md)
✓ 已定位对话位置 (conversation-position.md)

发现的研究空白:
1. 缺乏教育情境下的实证研究 (⭐⭐⭐⭐⭐)
2. "批判性思维"概念未被历史化 (⭐⭐⭐⭐)
3. 缺少跨文化比较研究 (⭐⭐⭐)

─────────────────────────────

[topic-explorer 接管]
✓ 阶段 3 完成

建议下一步:
A. 优化选题 (基于研究空白)
B. 查看详细文献对话
C. 继续导入更多文献
```

---

## 素材库集成 (调用 reference-library)

### 何时调用

- 用户触发: `导入文献 [path]`
- 检索计划生成后，建议用户导入文献

### 调用方式

**步骤 1: 验证路径**

```python
# 验证路径是否存在
if not exists(path):
    return f"❌ 路径不存在: {path}"

# 检查是否为文献文件夹
if not is_directory(path):
    return "❌ 请提供文献文件夹路径"
```

**步骤 2: 调用 reference-library**

```bash
# topic-explorer 自动切换到 reference-library skill
"正在调用 reference-library skill..."
```

**步骤 3: 验证输出**

```python
# 验证素材卡片是否生成
if not exists("assets/material_cards/"):
    return "❌ reference-library 未能生成素材卡片"

# 检查素材卡片数量
card_count = count_files("assets/material_cards/*.md")
if card_count == 0:
    return "⚠️ 未生成素材卡片"
```

**步骤 4: 更新 project.json**

```json
{
  "reference_library": {
    "status": "initialized",
    "material_count": 15,
    "card_count": 15,
    "last_updated": "2026-01-31T00:00:00Z"
  }
}
```

### 输入输出

**输入** (用户提供):
- 文献路径 (PDF 文件夹)

**输出** (reference-library 生成):
- `assets/material_cards/` - 素材卡片
- `assets/materials/` - 符号链接

**接口格式**: 详见 `../reference-library/SKILL.md`

---

## 非线性流程支持

Topic Explorer 支持灵活的非线性工作流程：

### 场景 1: 先有文献，后做选题

```
用户: [已有素材库]
用户: 选题探索 技术对教育的影响

topic-explorer:
  [阶段 1: Idea 捕获]
  ✓ idea-log.md

  检测到素材库 (15 篇文献)

  下一步:
  A. 生成检索方向 (补充新文献)
  B. 直接进行文献对话 (使用现有文献)

用户: B

topic-explorer: 正在调用 literature-dialogue skill...
[literature-dialogue 执行]
```

### 场景 2: 跳过检索，直接选题

```
用户: 选题探索 技术对教育的影响

topic-explorer:
  [阶段 1: Idea 捕获]
  ✓ idea-log.md

  下一步:
  A. 生成检索方向 (推荐)
  B. 直接进入选题优化 (如果有初步想法)

user: B

topic-explorer:
  [阶段 4: 选题优化]
  基于初步想法进行优化讨论...
```

### 场景 3: 迭代优化选题

```
用户: 优化选题 技术媒介与认知能力

topic-explorer:
  [读取 project.json]
  当前阶段: 5 (已完成)

  检测到已有文献对话

  [执行阶段 4: 选题优化]
  基于文献对话进行批判性讨论...
```

---

## 错误处理

### Skill 调用失败

**场景**: 调用的 skill 未能生成预期输出

**处理**:
```
❌ search-planner 未能生成 search-plan.md

可能的原因:
1. idea-log.md 格式不正确
2. idea-log.md 内容不完整
3. search-planner skill 内部错误

建议:
1. 检查 idea-log.md 是否完整
2. 手动触发: 检索方向 [主题]
3. 查看 search-planner/SKILL.md 了解详细要求
```

### 输入验证失败

**场景**: 必需的输入文件不存在

**处理**:
```
❌ 未找到素材卡片

请先建立素材库:
  导入文献 [路径]

素材库会生成素材卡片，包含:
- 文献元数据
- 核心论点
- 关键概念
- 局限性
```

---

## 质量保证

### 调用前检查

- [ ] 必需的输入文件存在
- [ ] 输入文件格式正确
- [ ] 用户了解即将调用的 skill

### 调用后验证

- [ ] 预期的输出文件已生成
- [ ] 输出文件格式正确 (YAML frontmatter)
- [ ] 输出内容完整 (非空、无缺失字段)

### 用户反馈

- [ ] 清晰告知用户正在调用哪个 skill
- [ ] 展示 skill 的输出摘要
- [ ] 提供下一步建议

---

## 相关文档

- **search-planner**: `../search-planner/SKILL.md`
- **literature-dialogue**: `../literature-dialogue/SKILL.md`
- **reference-library**: `../reference-library/SKILL.md`
- **共享接口**: `../shared/interfaces.md`
- **工作流程示例**: `../shared/workflow-examples.md`
