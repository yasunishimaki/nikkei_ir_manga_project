from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _bootstrap_import_path(project_root: Path) -> None:
    src_dir = project_root / "src"
    if src_dir.exists():
        sys.path.insert(0, str(src_dir))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="nikkei_ir_manga_project step runner")
    parser.add_argument(
        "--step",
        "--stage",
        dest="step",
        type=int,
        choices=[1, 2, 3, 4, 5],
        required=True,
        help="実行するステップ (1-5)",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path.cwd(),
        help="プロジェクトルート。省略時はカレントディレクトリ。",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="既存出力を上書きする場合に指定。",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project_root = args.project_root.resolve()
    _bootstrap_import_path(project_root)

    from nikkei_ir_manga.stages import run_step

    return run_step(step=args.step, project_root=project_root, force=args.force)


if __name__ == "__main__":
    raise SystemExit(main())
