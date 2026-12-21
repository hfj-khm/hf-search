"""価格表Excelから、医療機器届出番号・GTIN・JAN・医療機器の分類を index.html の「詳細」に入れる。

使い方:
  pip install openpyxl
  python3 tools/add_reg_data.py 価格表.xlsx index.html
  python3 tools/build_sw.py

価格表は「ヒューフレディグループ価格表」（2026-07-21版で確認）。
  1枚目 ヒューフレディ・パルメロ: ブランド, パートコード, 製品名, 医療機器届出番号, GTIN, JAN, 医療機器の分類
  2枚目 クロステックス:           ブランド, パートコード, 製品名, 販売名(=分類), 医療機器届出番号, GTIN, JAN
どちらも3行目が見出し、4行目からデータ。
2回目以降はデータだけを差し替える（表示用のコードは1回だけ入れる）。
アーティファクト版の index.html にもそのまま使える。
"""
import json
import re
import sys

import openpyxl


def s(v):
    return '' if v is None else str(v).strip()


def read_price_list(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    reg = {}
    for wi, ws in enumerate(wb.worksheets[:2]):
        for r in list(ws.iter_rows(values_only=True))[3:]:
            code = s(r[1])
            if not code:
                continue
            if wi == 0:
                todoke, gtin, jan, cls = s(r[3]), s(r[4]), s(r[5]), s(r[6])
            else:
                todoke, gtin, jan, cls = s(r[4]), s(r[5]), s(r[6]), s(r[3])
            if todoke in ('-', '－'):
                todoke = ''
            if gtin.isdigit():
                gtin = gtin.zfill(14)
            if jan.isdigit():
                jan = jan.zfill(13)
            reg[code] = [todoke, gtin, jan, cls]
    return reg


def patch(html, reg):
    blob = json.dumps(reg, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    tag = '<script type="application/json" id="reg-data">' + blob + '</script>\n'
    m = re.search(r'<script type="application/json" id="reg-data">.*?</script>\n', html, re.S)
    if m:  # update the data only
        return html[:m.start()] + tag + html[m.end():]
    m = re.search(r'<script type="application/json" id="memo-data">.*?</script>\n', html, re.S)
    html = html[:m.end()] + tag + html[m.end():]

    def rep(old, new):
        nonlocal html
        assert html.count(old) == 1, old
        html = html.replace(old, new)

    rep("  function cmtEsc(s){",
        """  // medical device notification number, GTIN, JAN and class, from the HuFriedyGroup price list
  var REG = {}; try{ REG = JSON.parse(document.getElementById('reg-data').textContent); }catch(e){}
  function regText(code){
    var r = REG[code]; if(!r) return '';
    return '【医療機器情報】\\n医療機器届出番号：' + (r[0] || 'なし') + '\\nGTIN：' + (r[1] || '－') + '\\nJAN：' + (r[2] || '－') + '\\n医療機器の分類：' + (r[3] || '－');
  }
  function cmtEsc(s){""")
    rep("""    var c = COMMENTS[code];
    if(!c || !c.length) return '';""",
        """    var c = (COMMENTS[code] || []).slice(), rt = regText(code);
    if(rt) c.push(rt);
    if(!c.length) return '';""")
    rep("""    h += row('カタログ', ps.map(""",
        """    h += row('医療機器情報', ps.map(function(p){ var t = regText(p.code); return t ? '<td class="c-note">' + escapeHtml(t.replace(/^【医療機器情報】\\n/, '')) + '</td>' : '<td class="c-none">－</td>'; }));
    h += row('カタログ', ps.map(""")
    return html


if __name__ == '__main__':
    xlsx, path = sys.argv[1], sys.argv[2]
    reg = read_price_list(xlsx)
    html = open(path, encoding='utf-8').read()
    prods = json.loads(re.search(r'<script type="application/json" id="product-data">(.*?)</script>', html, re.S).group(1))
    codes = [p['code'] for p in prods]
    hit = [c for c in codes if c in reg]
    miss_priced = [p['code'] for p in prods if p['code'] not in reg and p['price'] is not None]
    open(path, 'w', encoding='utf-8').write(patch(html, reg))
    print('価格表 %d品番 / アプリ %d品番 / 一致 %d品番' % (len(reg), len(codes), len(hit)))
    print('価格表にない販売中の品番 %d: %s' % (len(miss_priced), ' '.join(miss_priced[:30])))
    print('アプリにない価格表の品番:', ' '.join(sorted(set(reg) - set(codes))))
