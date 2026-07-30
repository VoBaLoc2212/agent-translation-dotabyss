# Archived workflow scripts

The scripts in this directory belong primarily to the legacy translation workflow:

```text
JP novels
→ EN matching
→ VI asset TXT
```

They are retained for historical reference, debugging and translation-memory extraction.

They must not be executed automatically during the active workflow:

```text
ja.json
→ semantic chunks
→ vi.json
```

Before executing any script in this directory, the agent must:

1. Read `TRANSLATION_PROGRESS_VI.md`.
2. Confirm that the script is compatible with the active workflow.
3. Explain why the script is required.
4. Confirm that it does not write to asset TXT output.
5. Prefer scripts located under the current V2 workflow directory.

Scripts with names containing the following terms should be treated as legacy by default:

* `asset`;
* `match_en`;
* `jp_en`;
* `translate_asset`;
* `build_vi_asset`.

Do not modify or delete historical output unless explicitly requested.
