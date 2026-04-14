from __future__ import annotations

import json
import re
import shutil
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Panel:
    panel_no: int
    title: str
    narration: str
    dialogue: str
    image_file: str


@dataclass
class Page:
    page_no: int
    title: str
    panels: list[Panel]


def run(project_root: Path, force: bool = False) -> int:
    script_path = _locate_script(project_root)
    if script_path is None:
        script_path = _create_default_script(project_root)
        print(f"[INFO] Default manga script created: {script_path}")

    markdown_text = script_path.read_text(encoding="utf-8")
    pages = _parse_script(markdown_text)
    if not pages:
        print("[ERROR] No pages were parsed from manga script markdown.")
        return 1

    company_name = _infer_company_name(script_path)

    manga_root = project_root / "output" / "manga"
    css_dir = manga_root / "css"
    images_dir = manga_root / "images"
    panel_images_dir = manga_root / "panel_images"
    manga_root.mkdir(parents=True, exist_ok=True)
    css_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)
    panel_images_dir.mkdir(parents=True, exist_ok=True)

    _write_text(css_dir / "style.css", _style_css(), force)
    _write_text(css_dir / "print.css", _print_css(), force)
    _ensure_panel_images(pages=pages, images_dir=images_dir, force=force)
    _sync_panel_images(images_dir=images_dir, panel_images_dir=panel_images_dir, force=force)

    prompt_records = _build_prompt_records(company_name=company_name, pages=pages)
    _write_text(
        manga_root / "image_prompt_list.json",
        json.dumps(prompt_records, ensure_ascii=False, indent=2) + "\n",
        force,
    )
    _write_text(
        manga_root / "image_prompt_list.md",
        _render_prompt_markdown(prompt_records),
        force,
    )

    page_files: list[str] = []
    for page in pages:
        filename = f"page{page.page_no}.html"
        page_files.append(filename)
        html = _render_page_html(page=page)
        _write_text(manga_root / filename, html, force)

    index_html = _render_index_html(pages=pages, page_files=page_files)
    _write_text(manga_root / "index.html", index_html, force)

    manifest = {
        "source_script": str(script_path),
        "company_name": company_name,
        "pages": [
            {
                "page_no": page.page_no,
                "title": page.title,
                "file": file,
                "panels": [
                    {
                        "panel_no": panel.panel_no,
                        "image_file": panel.image_file,
                        "narration": panel.narration,
                        "dialogue": panel.dialogue,
                    }
                    for panel in page.panels
                ],
            }
            for page, file in zip(pages, page_files)
        ],
    }
    _write_text(
        manga_root / "manifest.json",
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        force,
    )

    print("[INFO] Step5 completed with business-manga-generator outputs")
    print(f"[INFO] Open: {manga_root / 'index.html'}")
    return 0


def _infer_company_name(script_path: Path) -> str:
    parts = [p.lower() for p in script_path.parts]
    if "companies" in parts:
        idx = parts.index("companies")
        if idx + 1 < len(script_path.parts):
            return script_path.parts[idx + 1]
    return "sample_company"


def _build_prompt_records(company_name: str, pages: list[Page]) -> list[dict]:
    records: list[dict] = []
    for page in pages:
        for panel in page.panels:
            prompt = _build_prompt(company_name=company_name, page=page, panel=panel)
            records.append(
                {
                    "company_name": company_name,
                    "page_no": page.page_no,
                    "panel_no": panel.panel_no,
                    "image_file": panel.image_file,
                    "scene": panel.narration,
                    "dialogue": panel.dialogue,
                    "style": "Japanese business manga, university student audience, monochrome, simple line art, educational, not exaggerated",
                    "prompt": prompt,
                }
            )
    return records


def _build_prompt(company_name: str, page: Page, panel: Panel) -> str:
    dialogue = panel.dialogue if panel.dialogue else "セリフなし"
    return (
        f"{company_name} を題材にした就活生向けビジネス漫画。"
        f"Page {page.page_no} Panel {panel.panel_no}。"
        f"場面: {panel.narration}。"
        f"セリフ: {dialogue}。"
        "日本のビジネス漫画風、白黒、シンプル線画、誇張なし、"
        "教育用途で読みやすい構図。"
    )


def _render_prompt_markdown(prompt_records: list[dict]) -> str:
    lines = ["# image_prompt_list", ""]
    for rec in prompt_records:
        lines.append(f"## Page {rec['page_no']} / Panel {rec['panel_no']}")
        lines.append(f"- image_file: `{rec['image_file']}`")
        lines.append(f"- scene: {rec['scene']}")
        lines.append(f"- dialogue: {rec['dialogue'] or '（なし）'}")
        lines.append(f"- prompt: {rec['prompt']}")
        lines.append("")
    return "\n".join(lines)


def _ensure_panel_images(pages: list[Page], images_dir: Path, force: bool) -> None:
    for page in pages:
        for panel in page.panels:
            image_path = images_dir / panel.image_file
            if image_path.exists() and not force:
                print(f"[SKIP] Exists: {image_path}")
                continue
            png = _build_monochrome_panel_png(page_no=page.page_no, panel_no=panel.panel_no)
            image_path.write_bytes(png)
            print(f"[WRITE] {image_path}")


def _sync_panel_images(images_dir: Path, panel_images_dir: Path, force: bool) -> None:
    for image_path in sorted(images_dir.glob("panel*.png")):
        target = panel_images_dir / image_path.name
        if target.exists() and not force:
            continue
        shutil.copyfile(image_path, target)
        print(f"[WRITE] {target}")


def _build_monochrome_panel_png(page_no: int, panel_no: int) -> bytes:
    width, height = 1200, 900
    pixels = bytearray([255] * (width * height))

    def fill_rect(x0: int, y0: int, x1: int, y1: int, v: int) -> None:
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(width - 1, x1)
        y1 = min(height - 1, y1)
        for y in range(y0, y1 + 1):
            row = y * width
            for x in range(x0, x1 + 1):
                pixels[row + x] = v

    fill_rect(0, 0, width - 1, 10, 0)
    fill_rect(0, height - 11, width - 1, height - 1, 0)
    fill_rect(0, 0, 10, height - 1, 0)
    fill_rect(width - 11, 0, width - 1, height - 1, 0)

    fill_rect(20, 20, width - 21, 120, 230)
    fill_rect(20, 20, width - 21, 24, 0)
    fill_rect(20, 116, width - 21, 120, 0)

    fill_rect(60, 170, width - 61, 620, 245)
    fill_rect(60, 170, width - 61, 174, 0)
    fill_rect(60, 616, width - 61, 620, 0)
    fill_rect(60, 170, 64, 620, 0)
    fill_rect(width - 65, 170, width - 61, 620, 0)

    fill_rect(100, 670, width - 101, 840, 250)
    fill_rect(100, 670, width - 101, 674, 0)
    fill_rect(100, 836, width - 101, 840, 0)
    fill_rect(100, 670, 104, 840, 0)
    fill_rect(width - 105, 670, width - 101, 840, 0)

    seed = (page_no * 17 + panel_no * 29) % 5
    if seed == 0:
        fill_rect(130, 230, 360, 560, 220)
        fill_rect(420, 230, 820, 500, 235)
    elif seed == 1:
        fill_rect(180, 240, 520, 560, 225)
        fill_rect(580, 240, 980, 560, 235)
    elif seed == 2:
        fill_rect(150, 230, 1040, 350, 232)
        fill_rect(150, 380, 650, 560, 220)
    elif seed == 3:
        fill_rect(140, 220, 500, 600, 225)
        fill_rect(540, 220, 1030, 600, 238)
    else:
        fill_rect(150, 220, 1030, 420, 232)
        fill_rect(150, 450, 1030, 600, 220)

    marker_x = 40 + panel_no * 12
    marker_y = 40 + page_no * 8
    fill_rect(marker_x, marker_y, marker_x + 40, marker_y + 20, 0)

    return _encode_png_gray(width=width, height=height, pixels=pixels)


def _encode_png_gray(width: int, height: int, pixels: bytearray) -> bytes:
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        start = y * width
        raw.extend(pixels[start : start + width])

    compressed = zlib.compress(bytes(raw), level=9)

    def chunk(typ: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + typ
            + data
            + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        )

    signature = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    return signature + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")


def _locate_script(project_root: Path) -> Path | None:
    candidates = [project_root / "input" / "manga_script.md"]
    companies_root = project_root / "companies"
    if companies_root.exists():
        for company_dir in sorted(companies_root.iterdir()):
            if company_dir.is_dir():
                candidates.append(company_dir / "manga" / "manga_script.md")

    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _create_default_script(project_root: Path) -> Path:
    input_dir = project_root / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    path = input_dir / "manga_script.md"
    sample = (
        "# Page 1 はじめての統合報告書\n"
        "## Panel 1\n"
        "scene: 就活生が統合報告書を開いて戸惑っている\n"
        "dialogue: 統合報告書って、どこを見ればいいんだろう?\n\n"
        "## Panel 2\n"
        "scene: 先輩が読む順番を説明する\n"
        "dialogue: まず事業、次に人材戦略、最後に将来投資を見よう。\n\n"
        "# Page 2 志望動機につなげる\n"
        "## Panel 1\n"
        "scene: 二人で報告書のグラフを見ながらメモを取る\n"
        "dialogue: この企業は研究開発と海外展開が強みだね。\n\n"
        "## Panel 2\n"
        "scene: 就活生が納得して笑顔になる\n"
        "dialogue: 志望動機に説得力を持たせられそう!\n"
    )
    path.write_text(sample, encoding="utf-8")
    return path


def _parse_script(text: str) -> list[Page]:
    page_blocks = _split_by_h1(text)
    pages: list[Page] = []
    global_panel_index = 1

    for page_idx, (title, body) in enumerate(page_blocks, start=1):
        page_no = _extract_first_int(title) or page_idx
        panel_blocks = _split_by_h2(body)
        panels: list[Panel] = []

        if panel_blocks:
            for panel_idx, (panel_title, panel_body) in enumerate(panel_blocks, start=1):
                narration, dialogue = _extract_panel_text(panel_body or panel_title)
                image_file = f"panel{global_panel_index}.png"
                global_panel_index += 1
                panels.append(
                    Panel(
                        panel_no=panel_idx,
                        title=panel_title,
                        narration=narration,
                        dialogue=dialogue,
                        image_file=image_file,
                    )
                )
        else:
            fallback_lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
            for panel_idx, line in enumerate(fallback_lines[:4], start=1):
                image_file = f"panel{global_panel_index}.png"
                global_panel_index += 1
                panels.append(
                    Panel(
                        panel_no=panel_idx,
                        title=f"Panel {panel_idx}",
                        narration=line,
                        dialogue="",
                        image_file=image_file,
                    )
                )

        if panels:
            pages.append(Page(page_no=page_no, title=title, panels=panels))

    return pages


def _split_by_h1(text: str) -> list[tuple[str, str]]:
    parts = re.split(r"(?m)^#\s+", text)
    blocks: list[tuple[str, str]] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        lines = part.splitlines()
        title = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        blocks.append((title, body))
    return blocks


def _split_by_h2(text: str) -> list[tuple[str, str]]:
    parts = re.split(r"(?m)^##\s+", text)
    blocks: list[tuple[str, str]] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        lines = part.splitlines()
        title = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        blocks.append((title, body))
    return blocks


def _extract_panel_text(text: str) -> tuple[str, str]:
    narration = ""
    dialogue = ""

    for raw_line in text.splitlines():
        line = raw_line.strip()
        lower = line.lower()
        if lower.startswith("scene:") or line.startswith("状況:") or line.startswith("narration:") or line.startswith("地の文:"):
            narration = line.split(":", 1)[-1].strip()
        elif lower.startswith("dialogue:") or line.startswith("セリフ:"):
            dialogue = line.split(":", 1)[-1].strip()

    if not narration:
        narration = _first_nonempty_line(text)
    return narration, dialogue


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""


def _extract_first_int(text: str) -> int | None:
    m = re.search(r"(\d+)", text)
    return int(m.group(1)) if m else None


def _render_page_html(page: Page) -> str:
    panel_html = []
    for panel in page.panels:
        image_path = f"images/{panel.image_file}"
        panel_html.append(
            f"""
<article class="panel">
  <header class="panel-header">コマ {panel.panel_no}</header>
  <div class="panel-frame">
    <div class="panel-image-wrap">
      <img class="panel-image" src="{image_path}" alt="page {page.page_no} panel {panel.panel_no}" onerror="this.style.display='none'; this.parentElement.classList.add('is-missing');" />
      <div class="panel-placeholder">画像を配置してください: {image_path}</div>
    </div>
    <div class="panel-text">
      <p class="narration"><span class="label">ナレーション</span>{_escape_html(panel.narration or '（未記入）')}</p>
      <p class="dialogue"><span class="label">セリフ</span>{_escape_html(panel.dialogue or '（セリフなし）')}</p>
    </div>
  </div>
</article>
""".strip()
        )

    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{_escape_html(page.title)}</title>
  <link rel="stylesheet" href="css/style.css" />
  <link rel="stylesheet" href="css/print.css" media="print" />
</head>
<body>
  <main class="page">
    <header class="page-header">
      <p class="page-number">PAGE {page.page_no}</p>
      <h1>{_escape_html(page.title)}</h1>
      <a class="back-link" href="index.html">一覧に戻る</a>
    </header>
    <section class="panels">
      {'\n'.join(panel_html)}
    </section>
  </main>
</body>
</html>
"""


def _render_index_html(pages: list[Page], page_files: list[str]) -> str:
    items = []
    for page, file in zip(pages, page_files):
        items.append(
            f"<li><a href=\"{file}\">PAGE {page.page_no}: {_escape_html(page.title)}</a></li>"
        )

    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>漫画ページ一覧</title>
  <link rel="stylesheet" href="css/style.css" />
  <link rel="stylesheet" href="css/print.css" media="print" />
</head>
<body>
  <main class="index-page">
    <header class="index-header">
      <h1>就活生向けビジネス漫画</h1>
      <p>このページから各漫画ページを読むことができます。</p>
    </header>
    <nav class="index-nav">
      <ol>
        {'\n        '.join(items)}
      </ol>
    </nav>
  </main>
</body>
</html>
"""


def _style_css() -> str:
    return """* {
  box-sizing: border-box;
}

:root {
  --bg: #f7f7f7;
  --ink: #111;
  --line: #222;
  --muted: #666;
  --panel-bg: #fff;
}

body {
  margin: 0;
  color: var(--ink);
  background: var(--bg);
  font-family: "Yu Gothic", "Hiragino Kaku Gothic ProN", sans-serif;
  line-height: 1.6;
}

.page,
.index-page {
  max-width: 1040px;
  margin: 0 auto;
  padding: 20px 16px 48px;
}

.page-header,
.index-header {
  margin-bottom: 16px;
  border-bottom: 2px solid var(--line);
  padding-bottom: 10px;
}

.page-number {
  margin: 0;
  letter-spacing: 0.08em;
  color: var(--muted);
  font-size: 0.9rem;
}

h1 {
  margin: 6px 0;
  font-size: clamp(1.2rem, 2.5vw, 1.8rem);
}

.back-link {
  display: inline-block;
  margin-top: 8px;
  color: var(--ink);
}

.panels {
  display: grid;
  gap: 14px;
}

.panel {
  border: 2px solid var(--line);
  background: var(--panel-bg);
}

.panel-header {
  border-bottom: 1px solid var(--line);
  padding: 8px 10px;
  font-weight: 700;
}

.panel-frame {
  display: grid;
  grid-template-columns: 1fr;
}

.panel-image-wrap {
  position: relative;
  min-height: 220px;
  border-bottom: 1px solid var(--line);
  background: repeating-linear-gradient(
    45deg,
    #fefefe,
    #fefefe 12px,
    #f5f5f5 12px,
    #f5f5f5 24px
  );
}

.panel-image {
  width: 100%;
  height: auto;
  display: block;
}

.panel-placeholder {
  display: none;
  position: absolute;
  inset: 0;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 12px;
  color: #333;
  font-size: 0.95rem;
}

.panel-image-wrap.is-missing .panel-placeholder {
  display: flex;
}

.panel-text {
  display: grid;
  gap: 8px;
  padding: 10px;
}

.narration,
.dialogue {
  margin: 0;
  padding: 8px;
  border: 1px solid var(--line);
  background: #fff;
}

.narration .label,
.dialogue .label {
  display: inline-block;
  min-width: 6.5em;
  font-weight: 700;
  color: var(--muted);
}

.index-nav ol {
  margin: 0;
  padding-left: 1.2rem;
}

.index-nav li {
  margin: 8px 0;
}

@media (min-width: 768px) {
  .panels {
    grid-template-columns: 1fr 1fr;
  }

  .panel {
    min-height: 100%;
  }
}
"""


def _print_css() -> str:
    return """@page {
  size: A4;
  margin: 12mm;
}

body {
  background: #fff !important;
}

.page,
.index-page {
  max-width: none;
  padding: 0;
}

a {
  color: #000;
  text-decoration: none;
}

.panel {
  break-inside: avoid;
  page-break-inside: avoid;
}

.panel-image-wrap {
  min-height: 180px;
}
"""


def _write_text(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        print(f"[SKIP] Exists: {path}")
        return
    path.write_text(content, encoding="utf-8")
    print(f"[WRITE] {path}")


def _escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
