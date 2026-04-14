from __future__ import annotations

from pathlib import Path

from nikkei_ir_manga.pipelines.step1_collect_and_extract import run as run_step1
from nikkei_ir_manga.pipelines.step2_student_insights import run as run_step2
from nikkei_ir_manga.pipelines.step3_manga_script import run as run_step3
from nikkei_ir_manga.pipelines.step4_handbook import run as run_step4
from nikkei_ir_manga.pipelines.step5_manga_pages import run as run_step5


def run_step(step: int, project_root: Path, force: bool = False) -> int:
    _ensure_base_dirs(project_root)

    if step == 1:
        return run_step1(project_root=project_root, force=force)
    if step == 2:
        return run_step2(project_root=project_root, force=force)
    if step == 3:
        return run_step3(project_root=project_root, force=force)
    if step == 4:
        return run_step4(project_root=project_root, force=force)
    if step == 5:
        return run_step5(project_root=project_root, force=force)

    print(f"[ERROR] Unsupported step: {step}")
    return 1


def _ensure_base_dirs(project_root: Path) -> None:
    dirs = [
        project_root / "data",
        project_root / "data" / "award",
        project_root / "data" / "raw",
        project_root / "data" / "interim",
        project_root / "companies",
        project_root / "output",
        project_root / "logs",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
