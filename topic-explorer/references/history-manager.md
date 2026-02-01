# .growth/ 历史管理

## 三层结构

```
.growth/
├── timeline.md      # 时间线（每次调用更新）
├── epochs/          # 阶段记录（阶段完成创建）
└── mutations/       # 变更记录（重要变更创建）
```

## 更新时机

| 类型 | 时机 | 文件 |
|------|------|------|
| timeline | 每次调用完成 | .growth/timeline.md |
| epochs | 阶段完成时 | epoch-{NNN}-{stage}.md |
| mutations | 重要变更时 | mutation-{NNN}.md |

## 编号规则

- **epoch**: 001, 002...（三位数字）
- **mutation**: 001, 002...（三位数字）

## 项目状态字段

```json
{
  "current_stage": "exploration",
  "current_epoch": 1,
  "current_mutation": 0,
  "growth_initialized": true
}
```

详见: `context-loader.md`
