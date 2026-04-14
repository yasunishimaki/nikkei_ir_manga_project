# AGENTS.md

## Purpose
このリポジトリは、統合報告書の収集・分析・漫画化までを5ステップで実装する。

## Implementation Rules
- 言語はPython
- `main.py --step 1..5` で段階実行できる構造を維持する
- 各ステップ処理は `src/nikkei_ir_manga/pipelines/stepX_*.py` に実装する
- 実装初期はスタブでもよいが、入出力パスは固定して壊さない

## I/O Contract
- PDF保存先: `companies/<company_id>/source/`
- 抽出結果: `companies/<company_id>/extracted/`（JSON/Markdown）
- 漫画原稿: `companies/<company_id>/manga/manga_script.md`
- Step5最終出力（HTML漫画）:
  - `output/manga/index.html`
  - `output/manga/page*.html`
  - `output/manga/css/style.css`
  - `output/manga/css/print.css`
  - `output/manga/images/`

## Development Notes
- Step間の結合は `stages.py` でのみ管理する
- 各pipelineは `run(project_root: Path, force: bool = False) -> int` を基本形とする
- 失敗時は `0以外` を返す
- ログは `logs/` 配下に追記できる設計にする

## Non-goals (for scaffold phase)
- 初期段階で実データ取得を無理に完了させない
- Step5は画像生成API依存を中心にしない（HTML+CSSで成立させる）
