"""Choose 30 records per year without consulting the text or any outcome."""
import csv,json,hashlib
from pathlib import Path
rows=list(csv.DictReader(open('screen.csv')))
def order(r):return hashlib.sha256(('SKR-010-v1|'+r['openalex']).encode()).hexdigest()
pool=[r for y in ('2024','2025','2026') for r in sorted([r for r in rows if r['year']==y],key=order)[:30]]
abstracts=json.load(open('abstracts.json'))
Path('overlap.txt').write_text(''.join(r['ordinal']+'\t'+r['title']+'\t'+abstracts[r['openalex']]+'\n' for r in pool))
