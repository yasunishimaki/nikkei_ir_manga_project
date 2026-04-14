# nikkei_ir_manga_project

第5回日経統合報告書アワード（グランプリ + 準グランプリ企業12社）を対象に、
統合報告書PDFの収集から就活生向け情報抽出、漫画解説原稿、handbook、HTML漫画までを
段階実行で構築するPythonプロジェクトです。

## 目的
- 受賞企業一覧を取得
- 各社の統合報告書PDFを探索・保存
- 本文を抽出して就活生向けに要点化
- 企業別漫画解説原稿を生成
- 最終的にWebで読めてPDF化しやすいHTML漫画を生成

## 実装ステップ（--step 1〜5）
1. `Step1`: 受賞企業一覧取得、PDF探索、PDF保存、本文抽出、basic summary JSON保存
2. `Step2`: 就活生向け観点の情報抽出、企業比較表生成
3. `Step3`: 企業ごとの漫画解説原稿生成
4. `Step4`: 比較表 + 漫画原稿からhandbook生成
5. `Step5`: 漫画原稿MarkdownからHTML + CSSベースの漫画ページ生成

## 実行方法
```bash
python main.py --step 1
python main.py --step 2
python main.py --step 3
python main.py --step 4
python main.py --step 5
```

補助オプション:
```bash
python main.py --step 5 --project-root .
python main.py --step 5 --force
```

- `--force`: 既存出力を上書き
- `--project-root`: 実行対象ルートを指定

## ディレクトリ方針
```text
nikkei_ir_manga_project/
  data/
    award/
    raw/
    interim/
  companies/
    <company_id>/
      source/
      extracted/
      manga/
  output/
    step1/
    step2/
    step3/
    step4/
    manga/
      index.html
      page1.html
      page2.html
      css/
        style.css
        print.css
      images/
      panel_images/
      image_prompt_list.md
      image_prompt_list.json
  logs/
```

### `data/`
- 外部取得データ・中間データを保存

### `companies/`
- 企業単位成果物を保存
- `source/` PDF、`extracted/` JSON/Markdown、`manga/` 漫画原稿

### `output/`
- ステップ実行で生成される成果物を保存
- Step5は `output/manga/` にHTML漫画一式を生成

### `logs/`
- 実行ログ・調査用ログを保存

## Step5（新仕様）
- 漫画原稿Markdownを読み込み
- `#` 見出しをページ、`##` 見出しをコマとして解析
- `page1.html`, `page2.html` ... と `index.html` を生成
- 共通CSS (`css/style.css`) と印刷用CSS (`css/print.css`) を生成
- 各コマに画像領域・ナレーション・セリフを配置
- 画像未配置時はプレースホルダ表示（レイアウト崩れ防止）
- コマ画像の自動生成と `panel_images/` 同期を実施
- `image_prompt_list.md` / `image_prompt_list.json` を生成

## 拡張方針
- 各ステップ処理は `src/nikkei_ir_manga/pipelines/stepX_*.py` に実装
- Step5は `src/nikkei_ir_manga/pipelines/render_manga.py` を中核に拡張
- Canva等の外部ツールは将来アダプタとして追加（必須依存にしない）
