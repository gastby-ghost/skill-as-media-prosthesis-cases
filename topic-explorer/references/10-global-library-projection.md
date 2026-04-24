# 全局素材库投影

阶段1+ 探索性圆桌完成后自动触发，让新选题感知 `organized/` 中的已有论文。阶段4后可选重跑（研究问题明显变化时）。

## 投影流程

1. **Claude 生成 `topic-fingerprint.yaml`**（full 档）
   - 填写: core_concepts, synonyms, research_object, method_tendency, exclusions
   - Schema: `shared/schemas/topic-fingerprint-schema.yaml`
   - ⚠️ 低自由度：严格按 schema 格式

2. **运行 build_library_prior**
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.build_library_prior topics/<选题>
   ```

3. **展示匹配结果** → 向用户展示 library-prior.yaml 的 matched_themes、import_candidates、coverage_assessment

4. **用户确认导入清单** → 用户可删减 import_candidates

5. **运行 import_from_organized**
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.import_from_organized topics/<选题>
   ```

6. **运行 sync_materials_to_yaml**（同步 materials/ 论文到检索基线）
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.sync_materials_to_yaml \
     --materials topics/<选题>/materials \
     --yaml topics/<选题>/planning/merged-papers.yaml
   ```

7. **运行 build_materials_index**（刷新素材索引）
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.build_materials_index topics/<选题>
   ```

## 出口条件

- 论文已导入 `materials/`
- `merged-papers.yaml` 已同步（含 bibkey、authors、year、journal、bibtex）
- `materials-index.json` 已刷新

## 阶段4可选：重写 fingerprint

文献对话后研究问题明显变化时，可重写 fingerprint（tier 保持 full），重新 build_library_prior。

## 检查新鲜度

```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.check_prior_freshness topics/<选题>
```
