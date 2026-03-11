# nikkei_ir_manga_project

第5回日経統合報告書アワードの受賞企業を対象に、統合報告書PDF収集から就活生向け情報抽出、漫画解説書原稿生成、最終的な漫画制作までを段階的に自動化するPythonプロジェクトです。

## このプロジェクトで実現すること
1. 受賞企業一覧を取得する
2. 各社の統合報告書PDFを見つけて `companies/` 配下に保存する
3. PDF本文から就活生向け情報を抽出し、JSON/Markdownで保存する
4. 企業ごとの漫画解説書原稿をMarkdownで保存する
5. 原稿をもとに実際の漫画（スライド/画像）を生成する

## 第1段階から安全に進める設計
- `main.py` で `--stage 1..5` を指定して段階実行
- Stage 1 は「ローカル雛形作成のみ」でネットワークアクセスなし
- Stage 2〜5 は現時点で未実装ガード（誤って危険な処理が走らない）
- 既存ファイルの上書きは `--force` 指定時のみ

## 実行方法
```bash
python main.py --stage 1
```

上書きしたい場合:
```bash
python main.py --stage 1 --force
```

## 現在実装済み（最小）
- `main.py` による段階実行CLI
- `src/nikkei_ir_manga/stages.py`
  - Stage 1: ディレクトリ初期化 + `data/award/winners_normalized.json` テンプレート作成
  - Stage 2〜5: 未実装メッセージを返す安全ガード
- `pyproject.toml`（Pythonプロジェクト雛形）

## ディレクトリ構成案
```text
nikkei_ir_manga_project/
  README.md
  project_plan.md
  pyproject.toml
  main.py
  data/
    award/
      winners_normalized.json
    logs/
  companies/
    <company_id>/
      source/
        integrated_report_YYYY.pdf
      extracted/
        text_chunks.json
        jobhunting_summary.json
        jobhunting_summary.md
      manga/
        manga_script.md
        storyboard.json
        assets/
        final/
          manga_slides.pptx
          manga_pages/
  prompts/
    extract_jobhunting_info.md
    generate_manga_script.md
    generate_storyboard.md
  src/
    nikkei_ir_manga/
      __init__.py
      stages.py
      pipelines/
      services/
        winner_sources/
        ir_discovery/
        pdf/
        llm/
        render/
          canva_adapter.py
          chatgpt_adapter.py
          slide_renderer.py
  tests/
```

## 使用技術案
- Python 3.11+
- `httpx`（Web取得）
- `beautifulsoup4`, `lxml`（HTML解析）
- `pypdf` / `pdfplumber`（PDF抽出）
- `pydantic`（スキーマ）
- `pytest`（テスト）
- `ruff`（コード品質）

Stage 5候補:
- Canva API連携（利用可能な権限/API範囲を事前確認）
- ChatGPT APIでコマ割り案・画像プロンプト生成
- 代替としてPPTX/HTML出力を先に作り、手動でCanvaへインポート

## 処理フロー図（文章）
1. Stage 1: 初期化
- ディレクトリとテンプレートを作成

2. Stage 2: 収集
- 受賞企業一覧の正規化
- IRページ探索・PDF候補判定
- PDFを `companies/<company_id>/source/` に保存

3. Stage 3: 抽出
- PDF本文抽出とチャンク化
- 就活生向け要点を構造化
- `extracted/` にJSON/Markdown保存

4. Stage 4: 原稿生成
- 抽出結果をもとに漫画解説書を生成
- `manga/manga_script.md` を保存

5. Stage 5: 漫画制作
- 原稿をコマ単位の `storyboard.json` に分解
- 画像生成/素材配置/吹き出し配置を実行
- `manga/final/` に最終成果物（PPTX/画像）を保存

## 実装を5段階に分けたタスクリスト
1. Stage 1（実装済み: 安全ブートストラップ）
- [x] `main.py` の段階実行
- [x] 必須ディレクトリ作成
- [x] `winners_normalized.json` テンプレート生成
- [x] 上書き防止（`--force` のみ上書き）

2. Stage 2（次に実装）
- [ ] 受賞企業一覧の取得（最初は手動JSON入力）
- [ ] IR URL候補生成とURL正規化
- [ ] PDF候補抽出とスコアリング
- [ ] PDFダウンロードとメタデータ保存

3. Stage 3
- [ ] PDFテキスト抽出
- [ ] 就活生向け情報抽出（JSON/Markdown）
- [ ] 根拠ページ情報の付与

4. Stage 4
- [ ] 漫画原稿テンプレート定義
- [ ] 企業ごとの `manga_script.md` 生成
- [ ] 原稿の必須セクション検証

5. Stage 5
- [ ] `storyboard.json` 生成（ページ/コマ/セリフ/絵コンテ）
- [ ] レンダラー（Canva or ChatGPT or PPTX）実装
- [ ] 画像/スライド生成と `manga/final/` 出力
- [ ] 失敗時に手動編集しやすい中間ファイル出力

## Canva/外部ツール連携の考え方
- Codex単体でCanvaへ常時直接接続できるとは限らないため、通常はAPI連携スクリプトか中間形式（PPTX/PNG/JSON）を使う設計が安全です。
- まずは「Canva非依存の `storyboard.json` + `manga_slides.pptx`」を作ると、Canvaでも他ツールでも再利用できます。
- ChatGPTだけで完結させる場合は、画像生成とレイアウト指定をAPI経由で行い、最終出力を画像/PPTXに保存する方針が現実的です。

## 次に何を実装すべきか
1. Stage 2の `fetch_winners.py`
2. Stage 2の `discover_ir_pdf.py`
3. Stage 2の `download_pdf.py`
4. `stages.py` の Stage 2 接続

詳細は `project_plan.md` を参照してください。
