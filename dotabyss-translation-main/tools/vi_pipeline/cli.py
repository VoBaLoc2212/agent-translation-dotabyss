from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Sequence

# Support both `python -m vi_pipeline` and direct `python tools/vi_pipeline/cli.py`.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from vi_pipeline.config import project_paths
    from vi_pipeline.core import PipelineError, file_sha256, inventory as legacy_inventory, value_sha256
    from vi_pipeline.inventory import audit_repository
    from vi_pipeline.merge import merge_scene
    from vi_pipeline.patching import apply_scene_patch
    from vi_pipeline.prepare import prepare_scene
    from vi_pipeline.validate import validate_paths, write_structural_reports
else:
    from .config import project_paths
    from .core import PipelineError, file_sha256, inventory as legacy_inventory, value_sha256
    from .inventory import audit_repository
    from .merge import merge_scene
    from .patching import apply_scene_patch
    from .prepare import prepare_scene
    from .validate import validate_paths, write_structural_reports


def _emit(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vi_pipeline", description="Dot Abyss Vietnamese novel Workflow V2")
    parser.add_argument("--version", action="version", version="vi_pipeline 2.0")
    commands = parser.add_subparsers(dest="command", required=True)

    audit = commands.add_parser("audit", help="audit all novel scenes or one scene")
    audit.add_argument("--scene")
    audit.add_argument("--json-report")
    audit.add_argument("--no-progress-update", action="store_true")

    prepare = commands.add_parser("prepare", help="prepare one scene workspace")
    prepare.add_argument("--scene", required=True)
    prepare.add_argument("--chunk-size", type=int, default=30)
    prepare.add_argument("--context", type=int, default=5)
    prepare.add_argument("--force", action="store_true")

    merge = commands.add_parser("merge", help="merge translator partials; dry-run/staging by default")
    merge.add_argument("--scene", required=True)
    merge.add_argument("--apply", action="store_true")

    validate = commands.add_parser("validate", help="validate existing vi.json or workspace staging")
    validate.add_argument("--scene", required=True)
    validate.add_argument("--staging", action="store_true")

    patch = commands.add_parser("apply-patch", help="apply a guarded patch to scene vi.json")
    patch.add_argument("--scene", required=True)
    patch.add_argument("--patch", required=True)

    # Compatibility/read-only helpers retained for existing callers/tests.
    inv = commands.add_parser("inventory", help="legacy read-only inventory helper")
    inv.add_argument("novels_root")
    inv.add_argument("--progress")
    inv.add_argument("--json", action="store_true")
    hashing = commands.add_parser("hash")
    group = hashing.add_mutually_exclusive_group(required=True)
    group.add_argument("--file")
    group.add_argument("--value")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    paths = project_paths()
    try:
        if args.command == "audit":
            result = audit_repository(paths, scene_id=args.scene, update_progress_file=not args.no_progress_update, json_report=Path(args.json_report).resolve() if args.json_report else None)
            _emit(result)
            return 0
        if args.command == "prepare":
            _emit(prepare_scene(paths, args.scene, chunk_size=args.chunk_size, context=args.context, force=args.force))
            return 0
        if args.command == "merge":
            _emit(merge_scene(paths, args.scene, apply=args.apply))
            return 0
        if args.command == "validate":
            source = paths.novels_root / args.scene / "ja.json"
            target = paths.work_root / args.scene / "vi.staging.json" if args.staging else paths.novels_root / args.scene / "vi.json"
            report = validate_paths(args.scene, source, target)
            write_structural_reports(report, paths.work_root / args.scene / "reports")
            _emit(report.to_dict())
            return 0 if report.blocker_count == 0 else 1
        if args.command == "apply-patch":
            _emit(apply_scene_patch(paths, args.scene, Path(args.patch).resolve()))
            return 0
        if args.command == "inventory":
            _emit(legacy_inventory(args.novels_root, progress_path=args.progress))
            return 0
        if args.command == "hash":
            _emit({"sha256": file_sha256(args.file) if args.file else value_sha256(args.value)})
            return 0
    except (PipelineError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
