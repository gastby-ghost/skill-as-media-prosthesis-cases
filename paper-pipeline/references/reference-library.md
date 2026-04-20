# 阶段B: 文献分析详细文档

## 工作流程

```
步骤1: 素材卡片生成（增量）
  materials/*/content.md → reference.md
  ↓
步骤1.5: 筛选清理（curation）
  reference.md 中 curation=remove → 删除目录 + 黑名单
  ↓
步骤2: 翻译非中文论文（仅保留论文）
  content.md → content_zh.md（非中文论文，deepseek-reasoner 128k）
  ↓
步骤3: 文献对话生成（并行窗口）
  reference.md × N → 窗口1, 窗口2, ... → 整合 → 最终文档
```

## 窗口机制

### 并行独立窗口
```
窗口1(素材1-13)   ─┐
窗口2(素材14-26)  ─┼─→ 并行生成 → 阶段2:整合 → 最终输出
窗口3(素材27-39)  ─┘
```

- 所有窗口独立并行生成（无依赖）
- 每个窗口 ~90k tokens
- 最后统一整合

### 增量更新
```
已有窗口1-6(素材1-54) → 已有文档
     ↓
窗口7(素材55-64) + 已有文档 → 增量整合 → 更新后文档
```

## 6 种文档类型

| 文件 | 类型名 | 说明 |
|------|--------|------|
| `literature/literature-matrix.md` | literature_matrix | 文献对话矩阵 |
| `literature/research-gap.md` | research_gap | 研究空白分析 |
| `literature/conversation-position.md` | conversation_position | 对话位置定位 |
| `literature/methodology-landscape.md` | methodology_landscape | 方法论全景 |
| `literature/theoretical-framework.md` | theoretical_framework | 理论框架分析 |
| `literature/reading-guide.md` | reading_guide | 阅读导航 |

## 引用格式规范（强制）

**所有引用必须使用 `[编号] @citekey` 格式，缺一不可！**

| 格式 | 状态 |
|------|------|
| `[1] @smith2020` | ✅ 正确 |
| `[1]` | ❌ 只有编号 |
| `@smith2020` | ❌ 只有 citekey |
| `(Smith, 2020)` | ❌ 自然语言格式 |

后续处理脚本依赖完整引用格式进行解析和验证。

## 并发配置

| 阶段 | 默认并发 | 说明 |
|------|----------|------|
| 素材卡片 | 99 | DeepSeek API |
| 窗口生成 | 99 | 每窗口6种文档并行 |
| 整合 | 6 | 6种文档类型并行 |

## 底层模块（shared）

核心功能复用 `shared/` 模块：
- `shared/scripts/reference_library.py` - 统一入口脚本
- `shared/scripts/translate_content.py` - 独立翻译脚本
- `shared/services/reference/` - 卡片生成、对话生成、引用验证等
- `shared/services/paper_processing/translator.py` - 翻译服务
- `shared/lib/api_clients/llm/` - LLM 客户端和提示词
