# AGENTWORKING — Archived and One-Off Tools

This directory primarily contains experimental, scene-specific, and historical pipeline artifacts. Its default classification is `LEGACY_V1`; data outputs are historical/reference material.

Nothing in this directory may be executed automatically. It must not produce output for active Workflow V2.

## Default legacy indicators

Scripts containing names or logic such as the following are legacy by default:

- `asset`;
- `match_jp` / JP–EN matching;
- `build_vi_asset`;
- `translate_asset`;
- a concrete scene identifier such as `hmn_...`, `mas_...`, `hmr_...`, or `evs_...`.

Scene-specific scripts are one-off historical tools, not reusable V2 pipeline components.

## Before any manual execution

The operator must state:

1. exact input paths;
2. exact output/write paths;
3. expected side effects;
4. why V2 tools cannot perform the task;
5. backup/recovery method.

Do not use these scripts to create or update active V2 `vi.json` or legacy asset TXT unless the current user explicitly requests V1.

See `AGENTWORKING/LEGACY_MANIFEST.json` for conservative per-file classification. `UNCLASSIFIED` means the purpose is uncertain and must not be guessed or auto-run.
