from __future__ import annotations

import json
from pathlib import Path


def run(project_root: Path, force: bool = False) -> int:
    print("[INFO] Step3 scaffold started")

    company_dir = project_root / "companies" / "sample_company" / "manga"
    company_dir.mkdir(parents=True, exist_ok=True)

    script_path = company_dir / "manga_script.md"
    script = (
        "# Page 1 企業理解の導入\n"
        "## Panel 1\n"
        "scene: 就活生が統合報告書を開いて悩んでいる\n"
        "dialogue: 何を読めば企業理解につながるのかな?\n\n"
        "## Panel 2\n"
        "scene: 先輩がポイントを説明する\n"
        "dialogue: 事業、強み、人材戦略を見ると全体像がつかめるよ。\n\n"
        "# Page 2 働くイメージを具体化する\n"
        "## Panel 1\n"
        "scene: 人材育成のページを二人で確認している\n"
        "dialogue: 研修制度とキャリアパスが具体的に書かれているね。\n\n"
        "## Panel 2\n"
        "scene: 就活生がノートにメモを整理する\n"
        "dialogue: 自分が3年後にどう成長したいかも書けそう。\n\n"
        "# Page 3 志望動機に落とし込む\n"
        "## Panel 1\n"
        "scene: 中期戦略と投資計画の図を見ながら会話する\n"
        "dialogue: この会社は将来の重点分野が明確で安心感があるね。\n\n"
        "## Panel 2\n"
        "scene: 就活生が自信を持ってうなずく\n"
        "dialogue: 統合報告書の内容を根拠に志望動機を作ってみるよ!\n"
    )
    _write_text(script_path, script, force)

    index_dir = project_root / "output" / "step3"
    index_dir.mkdir(parents=True, exist_ok=True)
    index_path = index_dir / "manga_scripts_index.json"
    payload = {"companies": [{"company_id": "sample_company", "script_path": str(script_path)}]}
    _write_json(index_path, payload, force)

    print(f"[INFO] Step3 scaffold completed: {script_path}")
    return 0


def _write_text(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        print(f"[SKIP] Exists: {path}")
        return
    path.write_text(content, encoding="utf-8")
    print(f"[WRITE] {path}")


def _write_json(path: Path, payload: dict, force: bool) -> None:
    if path.exists() and not force:
        print(f"[SKIP] Exists: {path}")
        return
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[WRITE] {path}")
