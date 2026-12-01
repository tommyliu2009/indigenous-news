#!/usr/bin/env python3
"""由 news_db.json 產生 data.js（網站資料）。

只輸出已有合格摘要（summary_ok 且 50～200 字）的稿件。
示例／範例／示範稿一律不上線。
"""
import hashlib, json, sys

CATS = ['族群文化', '部落新聞', '語言復振', '傳統祭儀', '土地與權益', '國際原住民新聞', '政策與補助']
BANNED = ['受訪者表示', '部長表示', '主委表示', '根據本報採訪', '本報訊']

db = json.load(open('news_db.json'))
import sys as _s; _s.path.insert(0, '/workspace/shared-data'); import news_filter  # 共用過濾：刪檔名／網址／行政公告等，修正標題
db = news_filter.clean_db(db, 'news_db.json', site='indigenous-news')
st = json.load(open('source_status.json'))
_ready = [v for v in db.values() if v.get('summary_ok') and 50 <= len(v.get('summary', '')) <= 200]
_samples = [v for v in _ready if news_filter.is_sample_item(v)]
ok = [v for v in _ready if not news_filter.is_sample_item(v)]
if _samples:
    print('已排除示例／範例稿', len(_samples), '則，不上線')
errors = []
ids = set()

def item_id(v):
    if v.get('id'):
        return v['id']
    raw = (v.get('url') or v.get('title') or '').encode()
    return 'n-' + hashlib.sha1(raw).hexdigest()[:10]

for v in ok:
    if v.get('category') not in CATS:
        errors.append('分類不在範圍內：' + v.get('title', ''))
    if news_filter.is_sample_item(v):
        errors.append('示例稿不應進入上線清單：' + v.get('title', ''))
    i = item_id(v)
    if i in ids:
        errors.append('id 重複：' + i)
    ids.add(i)
if errors:
    print('\n'.join(errors))
    sys.exit(1)

def pub(v):
    o = {
        'id': item_id(v),
        'title': v['title'],
        'date': v['date'],
        'category': v['category'],
        'unit': v['unit'],
        'summary': v['summary'],
    }
    if v.get('url'):
        o['url'] = v['url']
    if v.get('topic'):
        o['topic'] = v['topic']
    if v.get('nation'):
        o['nation'] = v['nation']
    if v.get('nationId'):
        o['nationId'] = v['nationId']
    return o

items = sorted((pub(v) for v in ok), key=lambda v: (v['date'], v['id']), reverse=True)
open('data.js', 'w').write(
    'window.NEWS=' + json.dumps(items, ensure_ascii=False) + ';\n'
    'window.UPDATED=' + json.dumps(st['updated'], ensure_ascii=False) + ';\n'
)
print('網站資料', len(items), '則；未上線（待摘要）', len(db) - len(ok), '則')
