# 全局素材库投影

阶段1+ 探索性圆桌完成后自动触发，让新选题感知 `organized/` 中的已有论文。阶段4后可选重跑（研究问题明显变化时）。

## 投影流程（6步）

1. **Claude 生成 `topic-fingerprint.yaml`**（full 档）
   - 填写: core_concepts（含 `novelty` 字段）, synonyms, research_object, method_tendency, exclusions
   - Schema: `shared/schemas/topic-fingerprint-schema.yaml`
   - ⚠️ 低自由度：严格按 schema 格式
   - ⚠️ **novelty 区分**：`core_concepts` 支持两种格式：
     - 新格式（推荐）：`{name: "概念名", novelty: "original"|"established"}`
     - 旧格式（兼容）：纯字符串，默认 `novelty="established"`
     - `original`：选题原创概念，预期 organized/ 中无直接文献匹配 → gap 标记为 `expected_gap`（信息性）
     - `established`：已有学术概念，organized/ 中应有匹配 → gap 标记为 `actionable_gap`（需关注）

2. **运行 build_library_prior**
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.build_library_prior topics/<选题>
   ```
   - **新鲜度感知**：基于 fingerprint **内容 hash** 判断是否需要重建。fingerprint 和 search-context 均未变化 → 跳过并告知"prior is fresh"
   - **迭代感知**：检测到 `archive/epoch-*` 且 hash 未变时，自动跳过重建
   - **Materials 去重**：读取 `materials-index.json`，从 `import_candidates` 中自动排除已导入的论文
   - **Gap 分类**：`expected_gap`（original 概念，正常）vs `actionable_gap`（established 概念，需检索关注）

3. **展示匹配结果** → 向用户展示 library-prior.yaml 的 matched_themes、import_candidates、coverage_assessment
   - `expected_gap` 状态：新颖概念预期无文献匹配，是正常情况，不需额外关注
   - `actionable_gap` 状态：已有概念缺乏文献覆盖，说明需要在阶段2检索中定向补充
   - `[已去重]` 标记：表示候选列表已排除 materials/ 中已导入的论文

4. **用户确认导入清单** → 用户可删减 import_candidates
   - 如果 `build_library_prior` 跳过（hash 无变化），此步骤可跳过

5. **运行 stage_one_plus_plus**（统一 import + sync + index）
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.stage_one_plus_plus topics/<选题>
   ```
   可使用 `--skip-if-no-new` 在无新论文时自动跳过：
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.stage_one_plus_plus topics/<选题> --skip-if-no-new
   ```
   该脚本按顺序执行三道工序（每道幂等，可重复运行）：
   - `import_from_organized.import_papers()` → 从 organized/ 复制论文到 materials/
   - `sync_materials_to_yaml.sync_materials_to_yaml()` → 同步到 merged-papers.yaml
   - `build_materials_index.build_materials_index()` → 重建 materials-index.json

6. **写锚点文件** `exploration/.1pp-projected`

## 出口条件

- 论文已导入 `materials/`
- `merged-papers.yaml` 已同步（含 bibkey、authors、year、journal、bibtex）
- `materials-index.json` 已刷新
- `exploration/.1pp-projected` 已写入

## 迭代场景优化

当 `archive/epoch-*` 存在且 fingerprint 内容 hash 未变化时：
1. `build_library_prior` 自动跳过 → 用户无需等待重建
2. `stage_one_plus_plus --skip-if-no-new` 在 materials 无变化时自动跳过 → 无重复 import

当 fingerprint 内容变化时（如 epoch 2 圆桌修改了框架概念）：
1. `build_library_prior` 正常重建（hash 不同）
2. 自动去重：已导入的论文从 import_candidates 中排除
3. 用户只需关注新增的候选论文

## 阶段4可选：重写 fingerprint

文献对话后研究问题明显变化时，可重写 fingerprint（tier 保持 full），重新 build_library_prior。

## 检查新鲜度（诊断模式）

```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.check_prior_freshness topics/<选题>
```
