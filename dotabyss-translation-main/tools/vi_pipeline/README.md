# vi_pipeline V2

Standard-library pipeline for ordered flat Dot Abyss novel JSON.

Run from repository root:

```bash
python dotabyss-translation-main/tools/vi_pipeline/cli.py audit
python dotabyss-translation-main/tools/vi_pipeline/cli.py audit --scene <scene_id> --no-progress-update
python dotabyss-translation-main/tools/vi_pipeline/cli.py prepare --scene <scene_id>
python dotabyss-translation-main/tools/vi_pipeline/cli.py merge --scene <scene_id>
python dotabyss-translation-main/tools/vi_pipeline/cli.py merge --scene <scene_id> --apply
python dotabyss-translation-main/tools/vi_pipeline/cli.py validate --scene <scene_id>
python dotabyss-translation-main/tools/vi_pipeline/cli.py apply-patch --scene <scene_id> --patch <path>
```

## Safety defaults

- Git root and project paths are discovered; no drive is hard-coded.
- `ja.json` is read-only.
- Prepare writes only `work/vi_pipeline/<scene_id>/`.
- Translator partials must use the strict `scene_id/chunk_id/source_hash/entries[]` contract.
- Merge is staging-only unless `--apply` is present.
- Apply validates blockers, backs up existing `vi.json`, then uses temp + `os.replace`.
- Patches require matching source hash, exact key, and exact old value.
- Audit classifies historical outputs but never rewrites them.

## Tests

```bash
python -m unittest discover -s dotabyss-translation-main/tests/vi_pipeline -p "test_*.py"
```
