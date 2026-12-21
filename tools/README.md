# HF製品検索 作業用スクリプト

アプリ本体の更新や確認、チラシ作成に使うスクリプトです。リポジトリの一番上で実行します。

| スクリプト | 用途 |
|---|---|
| `build_sw.py` | `sw.js` を作り直す。アプリのファイルを変えたら必ず実行（スマホが新しい版を取りに行く） |
| `add_reg_data.py` | 価格表Excelから医療機器届出番号・GTIN・JAN・分類を「詳細」に入れる。新しい価格表が出たら再実行 |
| `render_vol4.py` | 総合カタログVol.4のPDFから312ページの画像を作る |
| `test_offline.js` | 通信を切った状態で検索・カタログ表示ができるか確認する |
| `flyer/screenshots.js` | チラシ用のアプリ画面3枚を撮る |
| `flyer/make_qr.py` | チラシ用のQRコードを作る |
| `flyer/make_pdf.py` | チラシをA4のPDFにする |

## よくある手順

新しい価格表が出たとき:

```
pip install openpyxl
python3 tools/add_reg_data.py 価格表.xlsx index.html
python3 tools/build_sw.py
```

そのあと main に push すると数分で公開され、スマホは次に開いたとき自動で更新されます。

必要なもの: Python 3、Node.js と Playwright（`test_offline.js`・`flyer/` 用）。
