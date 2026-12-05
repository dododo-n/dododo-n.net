# Dododo-n.net | NAVYFIELD Tools

オンライン海戦ゲーム NAVYFIELD の編成を比較し、対戦成績を閲覧するための非公式Webツール集です。ランキング・戦績などの統計データは、[NAVYFIELD公式サイト](https://www.navyfield.com/main.aspx)で公開されている情報を独自に集計しています。配布版の統計CSVには架空のデモ用成績を収録しています。Flaskで計算・集計結果を返し、JavaScriptでフォーム操作やデータ表示を行います。

| ツール | 機能 |
| --- | --- |
| [Sailor Calculator](nf_calculator_en/) | 国籍・兵種・レベルに応じた水兵能力の計算、装備データの参照、編成のJSON保存・読込 |
| [Stats Viewer](nf_stats/) | 累計・週間ランキング、プレイヤー検索と詳細、過去の記録、日本語・英語の表示切り替え |

[集計スクリプト](nf_stats/py/)では、ランキング・Hall of Fameの取得、前回との差分計算、ランキングと記録の生成を扱います。

## 日本語・英語の対応範囲

Stats Viewerは日本語・英語を切り替えられます。水兵計算機は公開サイトに日本語版と英語版があり、このリポジトリに収録している実装は英語版です。英語版の JP ボタンは公開サイトの日本語版を開きます。統計画面でも一部のCSS・JavaScriptを公開サイトから読み込みます。

## ローカルで試す

WindowsとPython 3.13を使う手順です。リポジトリ直下で実行します。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

別々のターミナルで、それぞれリポジトリ直下から起動します。

### Sailor Calculator

```powershell
Set-Location nf_calculator_en
..\.venv\Scripts\python.exe -m flask --app app run --port 5000
```

ブラウザーで [水兵計算機](http://127.0.0.1:5000/) を開きます。編成の保存で作られる `nf_sailor/` はGitの管理対象外です。

### Stats Viewer

```powershell
Set-Location nf_stats
..\.venv\Scripts\python.exe -m flask --app app run --port 5001
```

ブラウザーで [統計ビューア](http://127.0.0.1:5001/) を開きます。デモデータは架空の成績です。ID検索欄に `DemoCaptain1` を入力すると詳細を確認できます。デモの起動時に外部サイトから成績を取得する処理は走りません。

ルートの `index.html` は[稼働サイト](https://dododo-n.net/)へのリンク集です。計算機と統計ビューアの実行にはPythonサーバーが必要です。

