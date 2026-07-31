# Dot Abyss RPG/VN Vietnamese Translator Skill

This directory is the project-local Hermes skill for the active ordered-JSON Workflow V2.

## Authority

Read repository-root `.hermes.md` and `TRANSLATION_PROGRESS_VI.md` first. V2 translates scene `ja.json` values into same-folder `vi.json`; Japanese keys and order are immutable. `en.json` and legacy asset TXT are secondary references only.

## Structure

```text
dotabyss-rpg-vn-translator/
├── SKILL.md
├── README.md
├── install.ps1
├── docs/
├── references/
├── templates/
└── examples/
```

## Installation

Use the included installer if the skill is not already available, then open a new Hermes session. The install destination may vary by OS; do not embed project paths into the skill install path.

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1
```

Verify with:

```text
hermes skills list
/dotabyss-rpg-vn-translator
```

## Start V2

Use `CONTINUE_TRANSLATION.md` at repository root or the prompts in `docs/10-start-translation-prompts.md`.

Core commands:

```bash
python dotabyss-translation-main/tools/vi_pipeline/cli.py audit
python dotabyss-translation-main/tools/vi_pipeline/cli.py prepare --scene <scene_id>
python dotabyss-translation-main/tools/vi_pipeline/cli.py validate --scene <scene_id>
python dotabyss-translation-main/tools/vi_pipeline/cli.py merge --scene <scene_id>
```

## Safety

- Do not modify `ja.json`.
- Translators write only chunk partials; parent writes final `vi.json`.
- Preserve keys, order, tags, placeholders, and escapes exactly.
- Do not expose secrets or overwrite `.env`.
- V1 asset delimiter guidance applies only to archived unquoted TXT assets, never JSON.
- Review diff and QA reports before any final apply.
