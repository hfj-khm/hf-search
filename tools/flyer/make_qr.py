"""チラシ用のQRコード qr.png を作る。
使い方: pip install qrcode pillow ; python3 tools/flyer/make_qr.py [URL] [出力ファイル]
"""
import sys

import qrcode

url = sys.argv[1] if len(sys.argv) > 1 else 'https://hfj-khm.github.io/hf-search/'
out = sys.argv[2] if len(sys.argv) > 2 else 'qr.png'
q = qrcode.QRCode(border=1, box_size=12, error_correction=qrcode.constants.ERROR_CORRECT_M)
q.add_data(url)
q.make_image(fill_color='black', back_color='white').save(out)
print(out, url)
