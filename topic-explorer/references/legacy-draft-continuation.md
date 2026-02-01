# 历史论文草稿续接指南

## 背景

topic-explorer 支持识别和续接**自由格式论文草稿**——即已在 `.tex` 或 `.md` 文件中开始写作，但未纳入 topic-explorer 结构化管理的论文文件。

## 识别论文草稿

### 检测标准

满足以下条件即判定为自由格式论文草稿：

| 标志 | 说明 |
|------|------|
| 文件类型 | `.tex` 或 `.md` 文件 |
| 章节结构 | 包含章节标记（`\chapter`, `\section`, 或 `#` 标题） |
| 学术内容 | 包含研究问题、论证、文献引用等学术要素 |
| 无 project.json | 选题目录下缺少项目元数据 |
| 无 .growth/ | 缺少历史记录文件夹 |

### 常见场景

```
自由格式论文草稿:
├── old/main.tex                    # 已开始的论文
├── old/research_draft.md           # 写作中的草稿
└── papers/xxx/初稿.md              # 分散的论文文件

结构化项目:
├── project.json
├── exploration/
│   └── research-proposal.md
└── .growth/
    └── timeline.md
```

## 草稿续接流程

### 步骤 1：解析论文内容

从 .tex/.md 文件提取核心研究信息：

```python
def parse_paper_draft(file_path: str) -> dict:
    """
    解析论文草稿，提取核心信息

    Returns:
        {
            'title': str,              # 论文标题
            'research_question': str,  # 研究问题
            'thesis_statement': str,   # 论点陈述
            'keywords': list,          # 关键词
            'framework': str,          # 研究框架
            'stage_estimate': str,     # 写作阶段估计
            'content_summary': str,    # 内容摘要
        }
    """
    content = read_file(file_path)

    # 提取标题
    title = extract_title(content)  # \title{...} 或第一个 # 标题

    # 提取研究问题
    research_question = extract_research_question(content)

    # 提取核心论点
    thesis_statement = extract_thesis(content)

    # 提取研究框架（如有三元模型等）
    framework = extract_framework(content)

    # 估计写作阶段
    stage = estimate_writing_stage(content)

    return {
        'title': title,
        'research_question': research_question,
        'thesis_statement': thesis_statement,
        'framework': framework,
        'stage_estimate': stage,
        'content_summary': summarize_content(content),
    }
```

### 步骤 2：生成 project.json

```json
{
  "title": "人机物共进化传播史研究",
  "stage": "exploration",
  "status": "continued",
  "created": "2024-01-15T10:00:00Z",
  "continued_at": "2026-02-01T10:00:00Z",
  "source_draft": "old/main.tex",
  "thesis_statement": "物质性是传播基石、人是核心驱动力、机是驯服物质之方法",
  "framework": "三元互动模型 + 四阶段历史分期"
}
```

### 步骤 3：初始化 .growth/timeline.md

```markdown
# Timeline: 人机物共进化传播史研究

| 时间戳 | 事件 | 阶段 | 详细说明 |
|--------|------|------|----------|
| 2024-01-15 | 论文草稿创建 | - | 自由格式论文草稿 old/main.tex |
| 2026-02-01 | 草稿续接 | exploration | 纳入 topic-explorer 管理 |
```

### 步骤 4：对齐阶段

根据论文草稿的完成程度，跳至对应阶段：

| 论文进度 | 对齐阶段 | 跳过 |
|----------|----------|------|
| 仅有想法/大纲 | 阶段1 (Idea 捕获) | 无 |
| 有研究问题/框架 | 阶段2 (检索方向) | 阶段1 |
| 有文献综述 | 阶段3 (文献对话) | 阶段1-2 |
| 有完整论证 | 阶段4 (选题优化) | 阶段1-3 |
| 接近定稿 | 阶段5 (方案形成) | 阶段1-4 |

## 处理示例

### 示例 1：已有论点的论文草稿

**原始草稿** (`old/main.tex`):
```latex
\documentclass{article}
\title{人机物共进化传播史研究}

\begin{document}

\section{引言}
本研究探讨人类传播技术史的演进规律。

\section{核心论点}
物质性是传播的基石，人是核心驱动力，机是驯服物质之方法。

\section{三元互动模型}
人-机-物三元互动框架...

\section{历史阶段}
1. 口语-身体时代
2. 文字-印刷时代
3. 电子-机械时代
4. 数字-智能时代

\end{document}
```

**处理流程**:
1. 解析 → 提取论点、三元模型、四阶段框架
2. 生成 project.json
3. 初始化 .growth/
4. 对齐 → 阶段4 (选题优化)，已有完整论证框架
5. 输出 → optimization-notes.md → research-proposal.md

## 注意事项

1. **保留原始内容**: 续接时将原文件内容纳入 idea-log.md 或 assets/
2. **LaTeX 兼容**: 解析时处理 LaTeX 特殊字符和命令
3. **用户确认**: 续接前向用户确认解析的研究问题、论点、框架是否正确
4. **渐进式迁移**: 先建立结构化项目，论文内容可在后续迭代中逐步迁移
