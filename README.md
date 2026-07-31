# Agent Translation — Dot Abyss Vietnamese Workflow V2

This repository contains source/reference localization data, the Hermes translation skill, historical V1 tooling, and the active V2 pipeline for producing Vietnamese novel JSON.

## Repository architecture

```text
.
├── .hermes.md                         # project authority
├── TRANSLATION_PROGRESS_VI.md         # machine-readable progress authority
├── CONTINUE_TRANSLATION.md            # resume prompt
├── dotabyss-rpg-vn-translator/        # Hermes skill, guides, glossary, templates
├── dotabyss-translation-main/
│   ├── translations/novels/<scene_id>/
│   │   ├── ja.json                    # primary source
│   │   ├── en.json                    # secondary reference
│   │   └── vi.json                    # final V2 output
│   ├── tools/vi_pipeline/             # active standard-library CLI
│   ├── tests/vi_pipeline/             # unit tests and fixtures
│   └── work/vi_pipeline/              # generated per-scene workspace
├── AGENTWORKING/                      # archived/one-off V1 scripts; never auto-run
├── docs/workflow-v1/                  # archived workflow policy
├── docs/workflow-v2/                  # active workflow contracts
└── reports/                           # committed audit/inventory summaries
```

## Active workflow

```text
ja.json → audit/inventory → context → semantic chunks
→ translator partials → parent merge → structural QA
→ linguistic QA → guarded patch → vi.json → progress
```

`ja.json` is authoritative. `en.json`, old asset TXT, glossary, and translation memory are references only. Japanese JSON keys are immutable and ordered; only Vietnamese values may change.

## Archived workflow

`JP novels → EN matching → VI asset TXT` is `ARCHIVED` and `REFERENCE_ONLY`. See `docs/workflow-v1/README.md`. Do not run it unless the current request explicitly asks for V1.

## Install/use the Hermes skill

The project skill is in `dotabyss-rpg-vn-translator/`. Install it using the included installer when needed, open a new Hermes session, then invoke:

```text
/dotabyss-rpg-vn-translator
```

Project-root files use repository-relative paths; they are not resolved relative to the installed skill directory.

## Inventory progress

```bash
python dotabyss-translation-main/tools/vi_pipeline/cli.py audit
```

Read-only audit without changing progress:

```bash
python dotabyss-translation-main/tools/vi_pipeline/cli.py audit --no-progress-update --json-report reports/vi/inventory.json
```

## Prepare and validate a scene

```bash
python dotabyss-translation-main/tools/vi_pipeline/cli.py prepare --scene <scene_id>
python dotabyss-translation-main/tools/vi_pipeline/cli.py validate --scene <scene_id>
```

Translator agents write only chunk partials under `dotabyss-translation-main/work/vi_pipeline/<scene_id>/translated/`. Parent merge is dry-run by default:

```bash
python dotabyss-translation-main/tools/vi_pipeline/cli.py merge --scene <scene_id>
```

Only apply after blockers are zero:

```bash
python dotabyss-translation-main/tools/vi_pipeline/cli.py merge --scene <scene_id> --apply
```

## Continue translation

Use the prompt in `CONTINUE_TRANSLATION.md`. Selection order is:

```text
NEEDS_FIX → NEEDS_QA → PENDING → BLOCKED
```

## Recovery

Applying a merge or guarded patch creates a backup of an existing `vi.json` before atomic replacement. Runtime backups and temporary files are ignored by Git. Restore by copying the desired backup to `vi.json`, then re-run validation. Never restore by modifying `ja.json`.

## Tests

```bash
python -m unittest discover -s dotabyss-translation-main/tests/vi_pipeline -p "test_*.py"
python -m compileall -q dotabyss-translation-main/tools/vi_pipeline
```

## Non-negotiable data rules

- Never edit or translate Japanese keys.
- Never add, delete, normalize, or reorder keys.
- Preserve `<user>` exactly; it is not interchangeable with `%user%`.
- Preserve `<br>`, formatting tags, placeholders, and escapes exactly.
- Do not apply legacy asset delimiter rules to JSON strings.
- Do not mass-rewrite real `vi.json` during audit/refactor.
