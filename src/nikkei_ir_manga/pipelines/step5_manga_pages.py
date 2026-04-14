from __future__ import annotations

from pathlib import Path

from nikkei_ir_manga.pipelines import render_manga


def run(project_root: Path, force: bool = False) -> int:
    print("[INFO] Step5 started: HTML + CSS manga generation")
    return render_manga.run(project_root=project_root, force=force)
