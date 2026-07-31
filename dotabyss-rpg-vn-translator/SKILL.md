---
name: dotabyss-rpg-vn-translator
description: Translate and QA Dot Abyss ordered novel JSON from Japanese to Vietnamese using Workflow V2.
version: 2.0.0
author: Local User
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [gaming, translation, japanese, vietnamese, rpg, visual-novel]
    related_skills: []
---

# Dot Abyss RPG/VN Vietnamese Translator

## Workflow Authority

The active project workflow is V2:

```text
ja.json → inventory/context → semantic chunks → translator partials
→ parent merge → structural QA → linguistic QA → guarded patch
→ vi.json → progress update
```

V1 (`JP novels → EN matching → VI asset TXT`) is `ARCHIVED` and `REFERENCE_ONLY`. Never run it or write asset TXT unless the current user request explicitly invokes V1.

Project instruction priority is defined in repository-root `.hermes.md`. Current user instructions override all project files.

## JSON Novel Data Contract

A scene lives at:

```text
dotabyss-translation-main/translations/novels/<scene_id>/ja.json
dotabyss-translation-main/translations/novels/<scene_id>/en.json
dotabyss-translation-main/translations/novels/<scene_id>/vi.json
```

Novel files are ordered **flat JSON objects**, not nested localization trees. Each Japanese key is the immutable identity of one entry. In normal source files, the Japanese key and source value are equal.

Rules:

- `ja.json` is primary; `en.json` is secondary reference.
- Never modify `ja.json`.
- Never translate, normalize, add, remove, or reorder keys.
- Only Vietnamese values may change in `vi.json`.
- Preserve exact placeholders, tags, escapes, and their counts.
- `<user>` and `%user%` are different tokens.
- Asset TXT is not V2 output and its comma-delimiter rule does not apply to JSON.
- Use UTF-8, `ensure_ascii=False`, atomic replacement, and backup before replacing existing `vi.json`.

## Mandatory Reading Order

Repository files (resolve from Git root):

1. `.hermes.md`
2. `TRANSLATION_PROGRESS_VI.md`
3. `dotabyss-rpg-vn-translator/SKILL.md`
4. `docs/workflow-v2/` and the relevant skill docs

Skill-owned references (resolve from `dotabyss-rpg-vn-translator/`):

1. `docs/01-translation-workflow.md`
2. `docs/02-vietnamese-style-guide.md`
3. `docs/03-character-addressing.md`
4. `docs/04-file-format-and-tags.md`
5. `docs/05-wiki-research.md`
6. `docs/06-h18-scenes.md`
7. `docs/07-quality-assurance.md`
8. `docs/08-nemotron-free-workflow.md` (historical/provider-specific only)
9. `docs/09-project-folder-pipeline.md`
10. `docs/10-start-translation-prompts.md`
11. `references/glossary.tsv` and relevant character/context material

Do not use `${HERMES_SKILL_DIR}` for repository-root or scene paths.

## Sub-Agent Architecture

- Parent orchestrator owns scene selection, assignments, merge, final apply, progress, and acceptance.
- Use at most three translator agents concurrently per batch.
- Each translator owns exactly one non-overlapping partial:
  `dotabyss-translation-main/work/vi_pipeline/<scene_id>/translated/chunk_NNN.vi.json`.
- Translators never edit real `vi.json`.
- No two agents own the same file.
- First-pass QA agents are read-only and create reports.
- Fixers consume issues and create guarded patches under the scene workspace.
- Parent applies patches only after source hash, key, old value, and token checks pass.

## Scene Selection

Run V2 audit, then select:

```text
NEEDS_FIX → NEEDS_QA → PENDING → BLOCKED
```

Definitions come from `TRANSLATION_PROGRESS_VI.md`. Existing `vi.json` is never sufficient for `COMPLETED`; QA hashes must match the current source.

## Semantic Chunking

Because source is an ordered flat object, entry order is dialogue order.

- Chunks contain contiguous entries.
- Default 20–40 translation entries.
- Include up to five entries before and after as read-only context.
- Translation ranges may not overlap.
- Context-only entries never enter merge output.
- Use at most three chunks in one delegation batch.
- Adjust boundaries for semantic continuity; scripts cannot infer speakers perfectly.
- If speaker metadata is unavailable, use `speaker: null` and infer cautiously during linguistic QA.

## Translation Rules

- Produce natural Vietnamese with RPG/visual-novel rhythm; do not translate word-for-word.
- Preserve meaning, subject, agency, certainty, emotion, intimacy, implication, and lore.
- Keep character names per glossary.
- `Commander` / `指揮官` referring to the protagonist → `Chỉ Huy`.
- Default female ↔ Chỉ Huy addressing is em–anh / anh–em, overridden by character profile and scene context.
- Preserve justified special forms of address; do not mechanically keep or erase Japanese honorifics.
- Do not add explanations, lore, actions, or invented speakers.
- Do not leave unnecessary romanized Japanese such as `yoshi`, `iya`, or `etto`.
- Uncertainty belongs in notes/reports, never as `[[...]]` inside final `vi.json`.
- For sensitive/adult content, follow the active safety policy and preserve source-level tone without amplification or sanitization when processing is permitted.

## Structural QA

Run `validate` before apply/completion. Blockers include:

- malformed or duplicate-key JSON;
- root not an object;
- missing, extra, changed, or reordered Japanese keys;
- non-string values;
- changed `<user>`, `<br>`, tags, placeholders, or escapes;
- empty/punctuation-only translation;
- untranslated Japanese value or material Japanese script residue;
- source hash mismatch.

CJK punctuation in Vietnamese is reported according to policy. ASCII comma inside a JSON string is valid and must not be rewritten to legacy `‚`.

## Linguistic QA

First pass is read-only and writes `reports/linguistic-qa.json`. Check:

- meaning and subject;
- speaker/listener and addressing;
- character voice and glossary;
- natural Vietnamese;
- implications, emotion, agency, and lore;
- no invented content or unjustified romanization.

Each issue must identify the exact Japanese key, current translation, type, severity, explanation, direction, and context keys.

## Patch and Recovery

Fixers create patch JSON; they do not directly edit staging/final output. Apply only if:

- scene and current source hash match;
- key exists exactly;
- `old_value` equals current value;
- `new_value` is a string;
- exact placeholder/tag validation passes.

Reject stale patches. Before applying to real `vi.json`, create a backup and use temp-file + atomic replace. Retry a blocker at most three controlled rounds; then mark `BLOCKED` rather than making random edits.

## Progress Update

The updater may modify only the marker-managed region of `TRANSLATION_PROGRESS_VI.md`; preserve manual notes. Record ISO-8601 time, source/VI hashes, structural result, linguistic result, and status history. A changed source hash invalidates prior completion.

## Legacy Workflow Policy

`AGENTWORKING/`, V1 asset output, provider-specific documents, and old matching scripts are historical/reference material. Do not auto-run, migrate, delete, or use them as completion evidence. A manual V1 invocation must state exact inputs, outputs, side effects, and recovery plan.

## Completion Contract

A scene is `COMPLETED` only when:

- final `vi.json` parses with no duplicate keys;
- keys and key order exactly equal current `ja.json`;
- all values are strings;
- placeholders/tags/escapes match exactly;
- no structural blockers remain;
- linguistic QA passes;
- QA source hash equals current `ja.json` hash;
- progress records the final state.

Project work is complete only when commands were actually run, outputs verified, no `ja.json` or asset TXT was modified, no secret appears in diff, and every changed file is reported.
