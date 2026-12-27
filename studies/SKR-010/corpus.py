"""Construct the screening register locally. Never publish abstracts or author information."""
from pathlib import Path
from collections import Counter
import json,re,csv,hashlib,unicodedata,difflib,html
def norm(s):
 return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def unescape(s):
 return ' '.join(re.sub(r'<[^>]{1,130}>',' ',html.unescape(s)).split())
def reconstruct(idx):
 return unescape(' '.join(k for _,k in sorted((pos,k) for k,v in (idx or {}).items() for pos in v)))
def save(path,rows):
 with open(path,'w',newline='',encoding='utf-8') as f:
  c=csv.DictWriter(f,list(rows[0]));c.writeheader();c.writerows(rows)
def digest(x):
 return hashlib.sha256(x.encode()).hexdigest()
def load():
 rows=[]; abstracts={}; index={};duplicates=[]; pairs=[]
 for year in [2024,2025,2026]:
  for page in [1,2,3]:
   batch=json.loads(Path(f'raw/{year}-{page}.json').read_text())['results']
   assert len(batch)==100
   for i,x in enumerate(batch,1):
    ID=x['id'].split('/')[-1];title=unescape(x['title']);doi=(x.get('doi') or '').lower().strip()
    a=reconstruct(x['abstract_inverted_index'])
    assert x['publication_date'].startswith(str(year)) and ID not in abstracts
    rec=dict(ordinal=len(rows)+len(duplicates)+1,openalex=ID,year=year,date=x['publication_date'],type=x['type'],title=title,doi=doi)
    keys=(['doi:'+doi] if doi else [])+(['abstract:'+digest(norm(a))] if len(a)>420 else [])
    # Avoid collapsing distinct articles with the same generic title.
    words=set(norm(k) for k in a.lower().split() if norm(k))
    for old_title,old_words,old_id in pairs:
     if norm(title)==old_title and len(words&old_words)/max(1,len(words|old_words))>=.80:
      index['pair:'+old_id]=old_id
      keys.append('pair:'+old_id)
    pairs.append((norm(title),words,ID))
    prev=next((k for k in keys if k in index),None)
    if prev:
     duplicates.append({**rec,'retained':index[prev],'match':prev.split(':')[0]})
     continue
    for k in keys:index[k]=ID
    abstracts[ID]=a
    rows.append(rec)
 return rows,abstracts,duplicates
if __name__=='__main__':
 rows,aa,dups=load()
 print(len(rows),len(dups),Counter(x['year'] for x in rows),Counter(x['match'] for x in dups))
 save('screen.csv',rows);save('duplicates.csv',dups)
 Path('abstracts.json').write_text(json.dumps(aa,ensure_ascii=False))
 for d in dups:print('drop',d['match'],d['title'][:85])
