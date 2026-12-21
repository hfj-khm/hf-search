"""チラシ（Main.dc.html）をA4のPDFにする。

Main.dc.html はアーティファクト「HF製品検索 オフライン版 ディーラー向けチラシ」の写し。
画像はアーティファクト上の /_blob/... を、同じフォルダの s1.png・s2.png・s3.png・qr.png に置き換えて使う
（screenshots.js と make_qr.py で作る）。

使い方: python3 tools/flyer/make_pdf.py [出力PDF]
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'HF製品検索_オフライン版_ディーラー向けチラシ.pdf')
BLOBS = {
    'd66f2c873b0461614b8cc1ce63d9b664': 's1.png',
    'c624aac2e668daf2ea4e2f5b3fc1ada9': 's2.png',
    '5d32b1812140f5b924a1e39a6d4fd095': 's3.png',
    '26cbd446e3d6bd5f18720a8a029f46da': 'qr.png',
}
COLORS = {'navy': '#0B2545', 'teal': '#0E7C86', 'accent': '#F2C14E'}

src = open(os.path.join(HERE, 'Main.dc.html'), encoding='utf-8').read()
body = re.search(r'<x-dc>(.*)</x-dc>', src, re.S).group(1)
body = re.sub(r'<helmet>(.*?)</helmet>', r'\1', body, flags=re.S)
for k, v in COLORS.items():
    body = body.replace('{{' + k + '}}', v)
for k, v in BLOBS.items():
    body = body.replace('/_blob/' + k, v)
assert '{{' not in body
page = os.path.join(HERE, '_preview.html')
open(page, 'w', encoding='utf-8').write('<!doctype html><html lang="ja"><head><meta charset="utf-8"></head><body style="margin:0">' + body + '</body></html>')
js = """
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({viewport:{width:794,height:1123}});
  await p.goto('file://%s', {waitUntil:'networkidle'}); await p.evaluate(() => document.fonts.ready);
  await p.pdf({path:%r, width:'210mm', height:'297mm', printBackground:true, pageRanges:'1', margin:{top:0,right:0,bottom:0,left:0}});
  await b.close(); })();
""" % (page, OUT)
subprocess.run(['node', '-e', js], check=True)
os.remove(page)
print(OUT)
