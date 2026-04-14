from __future__ import annotations

from pathlib import Path


def run(project_root: Path, force: bool = False) -> int:
    print("[INFO] Step4 scaffold started")

    out_dir = project_root / "output" / "step4"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "handbook.md"

    content = (
        "# Job Hunting Handbook (Stub)\n\n"
        "## 企業比較\n"
        "- Step2の比較表をここに統合\n\n"
        "## 漫画解説\n"
        "- Step3の漫画原稿をここに統合\n"
    )

    if out_file.exists() and not force:
        print(f"[SKIP] Exists: {out_file}")
    else:
        out_file.write_text(content, encoding="utf-8")
        print(f"[WRITE] {out_file}")

    print(f"[INFO] Step4 scaffold completed: {out_file}")
    return 0
