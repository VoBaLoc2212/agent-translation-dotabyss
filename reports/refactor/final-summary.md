# Final Refactor Summary — Dot Abyss Workflow V2

Generated: `2026-07-30T23:32:45+07:00`

## Git

- Branch: `refactor/vi-workflow-v2`
- Starting commit: `99184ad Add JSON localization guidelines and archive legacy workflow scripts`
- Initial working tree: clean
- Commit/push: not performed (prohibited by this task)

## Sub-agents

1. **Repository auditor** — audited 4,283 tracked files and created the two `reports/refactor/` audit artifacts.
2. **Pipeline implementer** — created the initial standard-library core/tests; parent integrated the required scene-based modules, CLI, fixtures and regression fixes.
3. **Documentation reviewer** — converted owned docs to active V2, archived V1/provider assumptions, and created the Linguistic QA contract; parent aligned its final issue schema.

## Architecture before and after

Before: active and historical concepts still overlapped, generic JSON-path language conflicted with flat novel objects, and no accepted scene-based CLI/report/test contract existed.

After:

```text
ja.json → inventory → context → semantic chunks → translator partials
→ parent merge → structural QA → linguistic QA → guarded patch
→ vi.json → managed progress update
```

V1 asset TXT is archived/reference-only. `AGENTWORKING/` is non-executable by default and has a conservative manifest.

## Data inventory

- Scene with `ja.json`: **964**
- `PENDING`: **717**
- `IN_PROGRESS`: **0**
- `NEEDS_QA`: **37**
- `NEEDS_FIX`: **210**
- `BLOCKED`: **0**
- Confirmable `COMPLETED`: **0**
- Scene with paired `vi.json`: **247**
- Legacy asset TXT references: **165**
- Orphan VI without JA: `evs_10300010401`.

## Pipeline delivered

- Git-root discovery and repository-relative paths.
- Duplicate-key detection and flat ordered object/string contract.
- Exact key set/order validation.
- Exact placeholder/tag/escape/newline/tab comparison, including `<user>` versus `%user%` and `<br>` counts.
- Detection for untranslated values, kana, CJK residue/punctuation, romanized Japanese, empty and punctuation-only values.
- Complete scene workspace, source snapshot, contiguous chunks and read-only context.
- Strict translator partial contract with scene/chunk/hash/index/key/range guards.
- Dry-run staging merge, blocker gate, backup and UTF-8 atomic apply.
- Guarded patch by source hash, exact key and exact old value.
- Marker-only progress updates; matching structural/linguistic hashes required for completion.
- Baseline GitHub Action and documented strict-mode migration.

## Tests and commands

Unit tests: **29**, all passing.

```text
python3 -m unittest discover -s dotabyss-translation-main/tests/vi_pipeline -p 'test_*.py'
→ Ran 29 tests ... OK

python3 -m compileall -q dotabyss-translation-main/tools/vi_pipeline
→ exit 0

python3 dotabyss-translation-main/tools/vi_pipeline/cli.py audit
→ exit 0; reports generated and managed progress updated

python3 dotabyss-translation-main/tools/vi_pipeline/cli.py audit --no-progress-update --json-report /tmp/vi-final-audit.json
→ exit 0; JSON parsed

git diff --check
→ exit 0
```

## Self-repair log

1. Snapshot helper used the wrong tool-wrapper schema (`KeyError: content`, exit 1). Fixed with exact UTF-8 pathlib read; snapshot verified byte-equal to HEAD progress.
2. Direct `cli.py audit` failed relative imports (`ImportError`, exit 1). Fixed direct/package bootstrap and reran acceptance.
3. Expanded tests exposed module/function namespace shadowing (`TypeError: module object is not callable`). Fixed legacy import to `vi_pipeline.core.inventory`; rerun 29/29 pass.
4. First final-summary generator called a tool inside a list comprehension and hit wrapper limits (`KeyError: output`, exit 1). No output was written; replaced by one Git collection command and deterministic report generation.

## Real-scene smoke test

Scene: `evs_10200010201` (`NEEDS_QA`).

- Prepare exit 0; workspace created with 4 chunks.
- Validate existing output exit 0.
- Strict smoke partials were generated only in ignored runtime workspace from existing VI.
- Merge dry-run exit 0; staging equals existing VI.
- Real `vi.json` SHA-256 unchanged.
- No real `ja.json`, `vi.json`, or legacy asset TXT appears in Git diff.

## Legacy and history

- Audit classified all 4,283 tracked files.
- `AGENTWORKING/LEGACY_MANIFEST.json`: 60 conservative entries, all `safe_to_run_automatically: false`.
- Auditor found 167 potential asset writers and 258 scene-specific scripts; none were run/deleted.
- Original progress is preserved exactly at `docs/history/TRANSLATION_PROGRESS_VI_legacy_snapshot.md`.
- V1 assets, historical work outputs, source JA and existing VI remain unchanged.

## Remaining issues / decisions

- 210 scenes need fixes; 37 need linguistic QA; 717 are pending.
- Orphan `evs_10300010401/vi.json` needs a human policy decision because no paired `ja.json` exists.
- Repository-wide model linguistic QA was intentionally not run due cost; structural audit only.
- CI stays baseline until an accepted strict threshold is chosen.
- `POSSIBLY_REDUNDANT` history was retained; deletion requires a separate checksum-backed decision.

## Changed files (72 total; 61 newly created)

- `.github/workflows/vi-pipeline.yml`
- `.gitignore`
- `.hermes.md`
- `AGENTWORKING/LEGACY_MANIFEST.json`
- `AGENTWORKING/README.md`
- `CONTINUE_TRANSLATION.md`
- `README.md`
- `TRANSLATION_PROGRESS_VI.md`
- `docs/history/TRANSLATION_PROGRESS_VI_legacy_snapshot.md`
- `docs/workflow-v1/README.md`
- `docs/workflow-v2/ci-baseline-to-strict.md`
- `docs/workflow-v2/linguistic-qa-contract.md`
- `dotabyss-rpg-vn-translator/README.md`
- `dotabyss-rpg-vn-translator/SKILL.md`
- `dotabyss-rpg-vn-translator/docs/01-translation-workflow.md`
- `dotabyss-rpg-vn-translator/docs/04-file-format-and-tags.md`
- `dotabyss-rpg-vn-translator/docs/07-quality-assurance.md`
- `dotabyss-rpg-vn-translator/docs/08-nemotron-free-workflow.md`
- `dotabyss-rpg-vn-translator/docs/09-project-folder-pipeline.md`
- `dotabyss-rpg-vn-translator/docs/10-start-translation-prompts.md`
- `dotabyss-translation-main/tests/vi_pipeline/_support.py`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/cjk_punctuation/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/cjk_punctuation/vi.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/duplicate.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/duplicate_key/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/duplicate_key/vi.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/extra_key/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/extra_key/vi.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/malformed_json/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/missing_key/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/missing_key/vi.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/placeholder_changed/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/placeholder_changed/vi.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/progress.md`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/untranslated_value/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/untranslated_value/vi.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/valid_scene/ja.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/valid_scene/vi.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/vi_invalid.json`
- `dotabyss-translation-main/tests/vi_pipeline/fixtures/vi_valid.json`
- `dotabyss-translation-main/tests/vi_pipeline/test_inventory.py`
- `dotabyss-translation-main/tests/vi_pipeline/test_json_io.py`
- `dotabyss-translation-main/tests/vi_pipeline/test_merge.py`
- `dotabyss-translation-main/tests/vi_pipeline/test_patching.py`
- `dotabyss-translation-main/tests/vi_pipeline/test_pipeline.py`
- `dotabyss-translation-main/tests/vi_pipeline/test_prepare.py`
- `dotabyss-translation-main/tests/vi_pipeline/test_progress.py`
- `dotabyss-translation-main/tests/vi_pipeline/test_validate.py`
- `dotabyss-translation-main/tools/vi_pipeline/README.md`
- `dotabyss-translation-main/tools/vi_pipeline/__init__.py`
- `dotabyss-translation-main/tools/vi_pipeline/__main__.py`
- `dotabyss-translation-main/tools/vi_pipeline/chunking.py`
- `dotabyss-translation-main/tools/vi_pipeline/cli.py`
- `dotabyss-translation-main/tools/vi_pipeline/config.py`
- `dotabyss-translation-main/tools/vi_pipeline/core.py`
- `dotabyss-translation-main/tools/vi_pipeline/hashing.py`
- `dotabyss-translation-main/tools/vi_pipeline/inventory.py`
- `dotabyss-translation-main/tools/vi_pipeline/json_io.py`
- `dotabyss-translation-main/tools/vi_pipeline/merge.py`
- `dotabyss-translation-main/tools/vi_pipeline/models.py`
- `dotabyss-translation-main/tools/vi_pipeline/patching.py`
- `dotabyss-translation-main/tools/vi_pipeline/prepare.py`
- `dotabyss-translation-main/tools/vi_pipeline/progress.py`
- `dotabyss-translation-main/tools/vi_pipeline/validate.py`
- `reports/refactor/file-classification.json`
- `reports/refactor/final-summary.md`
- `reports/refactor/repository-audit.md`
- `reports/vi/inventory.json`
- `reports/vi/inventory.md`
- `reports/vi/legacy-cross-reference.json`
- `reports/vi/structural-issues.json`

## Start the next translation session

```text
/dotabyss-rpg-vn-translator

Tiếp tục workflow dịch V2 của project hiện tại.
Đọc .hermes.md, TRANSLATION_PROGRESS_VI.md và SKILL.md.
Chạy audit; chọn NEEDS_FIX → NEEDS_QA → PENDING → BLOCKED.
Không cho translator sửa trực tiếp vi.json; parent merge, validate, linguistic QA, patch và cập nhật progress.
```
