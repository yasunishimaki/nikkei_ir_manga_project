from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


def run(project_root: Path, force: bool = False) -> int:
    print("[INFO] Step1 scaffold started")

    out_dir = project_root / "output" / "step1"
    out_dir.mkdir(parents=True, exist_ok=True)

    payload = {
        "step": 1,
        "description": "Stub: winners -> pdf discovery -> download -> text extract -> basic summary",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": "scaffold_only",
        "next": "Implement real winner source and PDF extraction logic.",
    }

    out_file = out_dir / "basic_summary.json"
    _write_json(out_file, payload, force)

    print(f"[INFO] Step1 scaffold completed: {out_file}")
    return 0


def _write_json(path: Path, payload: dict, force: bool) -> None:
    if path.exists() and not force:
        print(f"[SKIP] Exists: {path}")
        return
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[WRITE] {path}")
