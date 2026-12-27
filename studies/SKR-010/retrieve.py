"""Retrieve stratified samples of scholarly records from OpenAlex. Re-runs can change with index updates."""
import json, time,sys,subprocess
from pathlib import Path
from urllib.parse import urlencode

AI='("large language model" OR "large language models" OR LLM OR LLMs OR "generative AI" OR ChatGPT OR "artificial intelligence")'
SEC='(cybersecurity OR "cyber security" OR "security operations" OR "security analyst" OR phishing OR "prompt injection" OR "security copilot" OR "threat intelligence" OR "cyber defense" OR "security awareness" OR "security governance" OR "cyber threats" OR "information security" OR "secure code" OR "vulnerability detection")'
def query(year,page):
    f=f'from_publication_date:{year}-01-01,to_publication_date:{year}-'+('12-27' if year==2026 else '12-31')+',language:en,has_abstract:true,type:article|preprint|review|book-chapter,title.search:'+AI+' AND '+SEC
    return 'https://api.openalex.org/works?'+urlencode(dict(filter=f,per_page=100,sample=300,seed=20261227,page=page,select='id,doi,title,publication_date,type,abstract_inverted_index,primary_location'))
def retrieve(year,page):
    dest=Path('raw')/f'{year}-{page}.json'
    if dest.exists():return
    dest.parent.mkdir(exist_ok=True)
    data=subprocess.check_output(['curl','--silent','--show-error','--max-time','75','--retry','2',query(year,page)])
    doc=json.loads(data)
    if 'results' not in doc: raise ValueError(str(doc)[:570])
    dest.write_bytes(data)
    print(dest,doc['meta']['count'],len(doc['results']),doc['results'][0]['title'][:80],flush=True)
    time.sleep(1)
if __name__=='__main__':
    for y in [2024,2025,2026]:
        for p in [1,2,3]:
            retrieve(y,p)
            if '--one' in sys.argv:sys.exit()
