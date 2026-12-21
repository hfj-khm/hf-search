"""総合カタログVol.4のPDFから、アプリ用のページ画像 vol4/p-001.jpg ～ p-312.jpg を作る。

使い方:
  pip install pymupdf pillow
  python3 tools/render_vol4.py カタログVol4.pdf vol4

PDFは公式サイトの HF-120J_2407_HuFriedyGroup_Japan_Catalog_Vol4_0_All_s.pdf（312ページ・A4）。
300dpi相当の 2480x3508 で書き出す。vol4/text.json の座標はこの大きさが前提。
画像を作り直したら、index.html の vol4Img() の ?v= と sw.js の IMG キャッシュ名を上げること。
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import pymupdf
from PIL import Image

W, H = 2480, 3508


def job(args):
    src, out, pages = args
    doc = pymupdf.open(src)
    for i in pages:
        pix = doc[i].get_pixmap(matrix=pymupdf.Matrix(300 / 72, 300 / 72), alpha=False)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples).resize((W, H), Image.LANCZOS)
        im.save('%s/p-%03d.jpg' % (out, i + 1), quality=82, optimize=True, progressive=True)
    return len(pages)


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    n = len(pymupdf.open(src))
    k = 4
    with ProcessPoolExecutor(k) as ex:
        done = sum(ex.map(job, [(src, out, range(j, n, k)) for j in range(k)]))
    print(done, 'pages')
