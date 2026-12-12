"""Only approved flan display changes; preserve unrelated owners, source segmentation, and fixed legacy."""
from pathlib import Path
import csv,gc,hashlib,io,json,re,unittest
ROOT=Path(__file__).resolve().parents[1]
CSV='世界语词根-汉字对应列表_参照2新割当_7791.csv'
CURRENT={'flan': '饼ᶠ'}
KEEPS={'sufle': '蛋奶酥', 'tort': '饼', 'biskvit': '饼ᴮ', 'pic': '饼ᴾ', 'vafl': '饼ⱽ', 'oblat': '饼ᴼ', 'kresp': '饼ᴷ', 'kraken': '饼ᴷᴷ', 'keks': '饼ᴷˢ', 'hosti': '圣饼', 'frukt': '果', 'desegn': '描ᴰ', 'piktur': '绘', 'pentr': '描', 'kvorum': '够数', 'ŝaŭm': '泡', 'ampol': '泡ᴬ', 'ven': '来'}
PRESERVED_HASHES = json.loads(Path(__file__).with_name('legacy_asset_sha256.json').read_bytes())
PRESERVED_FRAGMENT_SHA256={'JA': {'sufle': 'ff4bb3bf91cee51ac45feb22afa67aeaecc42a7086d6efe9c4f58a0b06916031', 'tort': '3015df38024c4dc3a97a7ce445cda4f658161a3511a82024c32de3dab4c758de', 'biskvit': '141ab898b336f9a91993c383a0e9005de502a83914fac37a82cd14d55b900429', 'kresp': 'ee54b09cef96b747b097ecc40e2bb10323a7e087ee4d48160d3c90bdd58fa599', 'frukt': 'd4b6f3d5449f3fd1baf7f7ea85174fef623defdb369e19618de09c26c3adafe5'}, 'ZH': {'sufle': 'ff4bb3bf91cee51ac45feb22afa67aeaecc42a7086d6efe9c4f58a0b06916031', 'tort': '3015df38024c4dc3a97a7ce445cda4f658161a3511a82024c32de3dab4c758de', 'biskvit': '141ab898b336f9a91993c383a0e9005de502a83914fac37a82cd14d55b900429', 'kresp': 'ee54b09cef96b747b097ecc40e2bb10323a7e087ee4d48160d3c90bdd58fa599', 'frukt': 'd4b6f3d5449f3fd1baf7f7ea85174fef623defdb369e19618de09c26c3adafe5'}, 'KO': {'sufle': 'ff4bb3bf91cee51ac45feb22afa67aeaecc42a7086d6efe9c4f58a0b06916031', 'tort': '3015df38024c4dc3a97a7ce445cda4f658161a3511a82024c32de3dab4c758de', 'biskvit': '141ab898b336f9a91993c383a0e9005de502a83914fac37a82cd14d55b900429', 'kresp': 'ee54b09cef96b747b097ecc40e2bb10323a7e087ee4d48160d3c90bdd58fa599', 'frukt': 'd4b6f3d5449f3fd1baf7f7ea85174fef623defdb369e19618de09c26c3adafe5'}}
RUBY=re.compile(r'<ruby>(.*?)<rt[^>]*>(.*?)</rt></ruby>',re.S)
BREAK=re.compile(r'<br\s*/?>',re.I)
def normalize(root):
 for a,b in zip(('c^','g^','h^','j^','s^','u^'),'ĉĝĥĵŝŭ'):root=root.replace(a,b)
 return root

def fragments(value):return [(BREAK.sub('',m[2]),m[1]) for m in RUBY.finditer(value)]
def strip(value):return re.sub('</?ruby>','',re.sub('<rt[^>]*>.*?</rt>','',value,flags=re.S))
class FlanAssignment20261118(unittest.TestCase):
 def test_current_manual_tables_and_preserved_assets(self):
  for lang in ('JA','ZH','KO'):
   data=ROOT/f'Esperanto-Kanji-Ruby-{lang}/app_data'
   table=dict(csv.reader(io.StringIO((data/CSV).read_text('utf-8-sig'))))
   for root,value in {**CURRENT,**KEEPS}.items():self.assertEqual(table[root],value,(lang,root))
  for rel,expected in PRESERVED_HASHES.items():
   self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),expected,rel)
 def test_all_global_and_local_root_labels(self):
  for lang in ('JA','ZH','KO'):
   data=ROOT/f'Esperanto-Kanji-Ruby-{lang}/app_data'
   payload=json.loads((data/'置換リスト_漢字.json').read_bytes())
   seen={root:0 for root in CURRENT}
   plant_pieces=0
   keep_seen={r:0 for r in ('sufle','tort','biskvit','kresp','frukt')}
   preserved_fragments={r:[] for r in keep_seen}
   for group,rows in payload.items():
    for row in rows:
     for root,glyph in fragments(row[1]):
      if normalize(root.lower())=='sor' and glyph=='胞ˢ':
       plant_pieces+=1
       continue
      if normalize(root.lower()) in keep_seen:
       preserved_fragments[normalize(root.lower())].append([group,row[0],root,glyph])
       keep_seen[normalize(root.lower())]+=1
      if normalize(root.lower()) in CURRENT:
       self.assertEqual(glyph,CURRENT[normalize(root.lower())],(lang,group,row[0],root))
       seen[normalize(root.lower())]+=1
   self.assertTrue(all(seen.values()))
   self.assertTrue(all(keep_seen.values()))
   for root,values in preserved_fragments.items():
    digest=hashlib.sha256(json.dumps(values,ensure_ascii=False).encode()).hexdigest()
    self.assertEqual(digest,PRESERVED_FRAGMENT_SHA256[lang][root],(lang,root,'preserved occurrences changed'))
   self.assertGreater(plant_pieces,0)
   global_rows={r[0]:r[1] for r in payload[next(k for k in payload if k.startswith('全域'))]}
   self.assertEqual(fragments(global_rows['fruktoflan']),[('frukt','果'),('flan','饼ᶠ')])
   self.assertEqual(strip(global_rows['fruktoflan']),'果o饼ᶠ')
   local={r[0]:r[1] for r in payload[next(k for k in payload if k.startswith('局部'))]}
   for root,value in CURRENT.items():
    for variant in (root,root.title(),root.upper()):self.assertEqual(fragments(local[variant]),[(variant,value)])
   if lang=='JA':
    pure=json.loads((data/'置換リスト_漢字_純粋置換.json').read_bytes())
    self.assertEqual(list(payload),list(pure))
    for group,rows in payload.items():
     self.assertEqual(len(rows),len(pure[group]))
     for row,p in zip(rows,pure[group]):self.assertEqual(p,[row[0],strip(row[1]),*row[2:]])
    del pure
   del payload,local;gc.collect()
if __name__=='__main__':unittest.main()
