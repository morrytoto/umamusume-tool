# -*- coding: utf-8 -*-
"""由自有技能描述推測每匹馬的位置傾向，輸出 _tendency.json。

推斷規則本身在 _tendency.py（通用模組），本檔只負責批次跑全庫並落盤。
"""
import io
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from umalib.tendency import guess  # noqa: E402

um = json.load(io.open(os.path.join(BASE, '馬娘庫.json'), encoding='utf-8'))['horses']

out = {}
for h in um:
    out[h['card_id']] = guess(h)

io.open(os.path.join(BASE, '_tendency.json'), 'w', encoding='utf-8').write(
    json.dumps(out, ensure_ascii=False, indent=1))
for k, v in out.items():
    print('%-8s %-10s %-4s %s｜%s' % (k, v['name'], v['tag'], v['src'] or '-', v['why']))
