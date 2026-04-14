# project_plan.md

## 1. ゴール
第5回日経統合報告書アワード対象企業の統合報告書を材料に、
就活生向けビジネス漫画解説書を自動生成し、最終的にHTML漫画として配布可能にする。

## 2. スコープ
- 対象企業: グランプリ + 準グランプリ（12社想定）
- 入力: 企業情報、IRページ、統合報告書PDF
- 出力: 要約JSON/Markdown、比較表、漫画原稿、handbook、HTML漫画

## 3. 5ステップ実装計画

### Step1: 収集と基礎抽出
- 受賞企業一覧取得
- PDF探索とダウンロード
- PDF本文抽出
- basic summary JSON保存

成果物:
- `data/award/winners_normalized.json`
- `companies/<company_id>/source/*.pdf`
- `output/step1/basic_summary.json`

### Step2: 就活生向け分析
- 観点別抽出（事業、強み、人材戦略、キャリア、リスク、将来戦略）
- 企業比較表生成

成果物:
- `companies/<company_id>/extracted/jobhunting_summary.json`
- `output/step2/company_comparison.md`

### Step3: 漫画解説原稿
- 企業別の漫画解説原稿生成

成果物:
- `companies/<company_id>/manga/manga_script.md`
- `output/step3/manga_scripts_index.json`

### Step4: handbook生成
- 比較表 + 漫画原稿を統合
- 就活生向け冊子形式のhandbookを生成

成果物:
- `output/step4/handbook.md`

### Step5: HTML漫画生成（新仕様）
- 漫画原稿Markdownを読み込む
- ページ/コマ構成を解析する
- `page1.html`, `page2.html` などを生成する
- `index.html` で全ページを辿れるようにする
- `css/style.css`（表示用）と `css/print.css`（印刷/PDF用）を生成する
- 画像未生成でも読めるようにプレースホルダを表示する
- 後から `images/panel*.png` を差し込める構造にする

成果物:
- `output/manga/index.html`
- `output/manga/page*.html`
- `output/manga/css/style.css`
- `output/manga/css/print.css`
- `output/manga/images/`

## 4. 実行設計
- エントリポイント: `main.py`
- 実行形式: `python main.py --step {1..5}`
- 制御: `src/nikkei_ir_manga/stages.py`
- 実処理: `src/nikkei_ir_manga/pipelines/stepX_*.py`
- Step5中核: `src/nikkei_ir_manga/pipelines/render_manga.py`

## 5. 今回の到達点
- Step5をHTML + CSS中心に変更
- 画像API依存を中心から外し、後差し込み可能な画像構造に統一
- Web閲覧とA4印刷/PDF化を両立しやすい構成を採用

## 6. 次の実装優先度
1. Step1の実データ対応
2. Step2抽出スキーマと比較表品質向上
3. Step3原稿テンプレート強化
4. Step5のコマ割りテンプレート高度化（企業ごとの差分対応）
