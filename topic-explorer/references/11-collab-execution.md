# 多 LLM 协作执行

圆桌讨论支持调用多个外部 LLM（GPT-4o/Gemini/DeepSeek 等）扮演不同专家角色，产生真正的视角多样性。适用于阶段1+、4a、5+的圆桌。

## 执行流程

1. **Claude Code 构造 prompt**：基于 roundtable-mechanism.md 的选人规则确定讨论问题
2. **调用 executor**：Bash 执行 `collaboration_executor`，传入 workflow + topic + prompt
3. **读取 JSON 结果**：解析各角色/模型的发言
4. **Claude Code 编排**：综合发言、找裂缝、构造追问（如有需要再次调用 executor）
5. **写文件**：将综合结果写入对应的 roundtable 文件

## 调用方式

```bash
# 完整圆桌（所有角色并行）
PYTHONPATH=.claude/skills uv run python -m shared.scripts.collaboration_executor \
  --workflow .claude/skills/topic-explorer/workflows/stage4a-roundtable.yaml \
  --topic topics/<选题> \
  --prompt "基于文献综述的发现，你的研究方案最致命的弱点在哪里？"

# 追问特定角色
PYTHONPATH=.claude/skills uv run python -m shared.scripts.collaboration_executor \
  --workflow .claude/skills/topic-explorer/workflows/stage4a-roundtable.yaml \
  --topic topics/<选题> \
  --role domain_critic --profile collab_gpt4o \
  --prompt "你提到XXX是致命弱点，但YYY似乎可以回应这个攻击，你怎么看？"
```

## 职责边界

| 职责 | 执行者 | 原因 |
|------|--------|------|
| 选专家、构造讨论问题 | Claude Code | 需理解讨论走向 |
| 并行调用多模型 API | executor (Python) | LLMClient 并发控制 |
| 综合发言、找裂缝、追问 | Claude Code | 需理解内容、动态决策 |
| 写文件、更新状态 | Claude Code | 原生能力 |

## 降级策略

若 executor 调用失败（API 不可用、配置错误等），回退到 Claude Code 原生一人分饰多角模式，不阻塞流程。
