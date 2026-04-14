from __future__ import annotations

from datetime import datetime
from pathlib import Path


def run(project_root: Path, force: bool = False) -> int:
    print("[INFO] Step2 scaffold started")

    out_dir = project_root / "output" / "step2"
    out_dir.mkdir(parents=True, exist_ok=True)

    out_file = out_dir / "company_comparison.md"
    content = (
        "# Company Comparison (Stub)\n\n"
        f"Generated at: {datetime.now().astimezone().isoformat(timespec='seconds')}\n\n"
        "| Company | Business Overview | Strengths | Human Capital | Risks |\n"
        "|---|---|---|---|---|\n"
        "| sample_company | TODO | TODO | TODO | TODO |\n"
    )

    _write_text(out_file, content, force)
    print(f"[INFO] Step2 scaffold completed: {out_file}")
    return 0


def _write_text(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        print(f"[SKIP] Exists: {path}")
        return
    path.write_text(content, encoding="utf-8")
    print(f"[WRITE] {path}")
