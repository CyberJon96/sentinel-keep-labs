"""SKR-010. Standard-library analysis for the frozen evidence register. Run from the study directory."""
import json, math, re, csv, hashlib, statistics
from collections import Counter
from pathlib import Path
def read(f):
 with open(f,encoding='utf-8') as h: return list(csv.DictReader(h))
def write(f,rows):
 with open(f,'w',newline='',encoding='utf-8') as h:
  w=csv.DictWriter(h,list(rows[0]));w.writeheader();w.writerows(rows)
terms={
 'miss_language':r'\b(?:missed (?:threats?|attacks?|alerts?|detections?|incidents?|cases?)|false[- ]negative[s]?|fnrs?|miss rates?|undetected)\b',
 'detection_language':r'\b(?:recall|sensitivity|true[- ]positive[s]?|tprs?|detection rate[s]?)\b',
 'accuracy':r'\baccuracy\b',
 'false_positive':r'\bfalse[- ]positive[s]?\b|\bfprs?\b',
 'false_negative':r'\bfalse[- ]negative[s]?\b|\bfnrs?\b',
 'benchmark':r'\bbenchmark(?:s|ing|ed)?\b',
 'field':r'\breal[- ]world\b',
 'people':r'\b(?:participants?|user stud(?:y|ies)|interview(?:s|ed|ing)?|human subjects?|respondents?|surveyed)\b',
 'workforce':r'\b(?:job postings?|vacanc(?:y|ies)|hiring|headcounts?|salar(?:y|ies)|career\w*|workforce|employment|labou?r market|skills? gap|job displacement|unemployment|job market)\b',
 'governance':r'\b(?:governance|compliance|polic(?:y|ies)|audit(?:s|ing)?)\b',
 'phishing':r'phish',
 'injection':r'\bprompt[- ]injections?\b',
 'soc':r'\b(?:SOCs?|security operations?|incident response|alert triage)\b',
 'validation':r'\b(?:external validation|out[- ]of[- ](?:sample|distribution)|cross[- ]dataset|temporal split|time[- ]based split|independent test set|held[- ]out)\b'}
def flags(s):
 return {k:int(bool(re.search(p,s,re.I))) for k,p in terms.items()}
def counts(rs):
 c={k:sum(int(r[k]) for r in rs) for k in terms}
 c.update(n=len(rs),accuracy_and_detection_or_miss=sum(int(r['accuracy'])*max(int(r['miss_language']),int(r['detection_language'])) for r in rs),accuracy_and_fp=sum(int(r['accuracy'])*int(r['false_positive']) for r in rs),accuracy_and_fn=sum(int(r['accuracy'])*int(r['false_negative']) for r in rs),accuracy_and_either=sum(int(r['accuracy'])*max(int(r['false_negative']),int(r['false_positive'])) for r in rs),bench_and_people=sum(int(r['benchmark'])*int(r['people']) for r in rs),field_and_validation=sum(int(r['field'])*int(r['validation']) for r in rs))
 return c
def mapdata():
 rs=read('register.csv')
 assert len(rs)==len(set(x['openalex'] for x in rs))==897
 return {'all':counts(rs),'titles':counts([flags(r['title']) for r in rs]),'by_year':{str(y):counts([r for r in rs if r['year']==str(y)]) for y in range(2024,2027)},'article_only':counts([r for r in rs if r['type']=='article']),'type':dict(Counter(x['type'] for x in rs)),'doi_missing':sum(not r['doi'] for r in rs)}
def tag():
 rows=read('screen.csv')
 aa=json.load(open('abstracts.json'))
 for r in rows:
  assert r['title'][0] not in '+=-@'
  r.update(flags(r['title']+' '+aa[r['openalex']]))
 write('register.csv',rows)
def effect(row):
 a,n,b,m=row
 l=math.log((a/n)/(b/m));v=1/a-1/n+1/b-1/m
 return [l,v]
def ci(l,v):
 return [math.exp(l),math.exp(l-1.96*math.sqrt(v)),math.exp(l+1.96*math.sqrt(v))]
def meta(rows):
 # Common-effect inverse variance summary; recipient-level approximation conditional on these fixed messages.
 pairs=list(map(effect,rows));w=[1/v for l,v in pairs]; den=sum(w)
 mu=sum(x*l for x,(l,v) in zip(w,pairs))/den
 q=sum(x*(l-mu)**2 for x,(l,v) in zip(w,pairs))
 return dict(rows=rows,risks=[[a/n,b/m] for a,n,b,m in rows],n=sum(n+m for a,n,b,m in rows),clicks=sum(a+b for a,n,b,m in rows),RR_CI=[ci(*p) for p in pairs],weight=[x/den for x in w],pooled=ci(mu,1/den),Q=q,df=len(rows)-1,equal_log_weight=math.exp(statistics.mean(l for l,v in pairs)))
def elapsed(rows):
 m=sum(r[0] for r in rows); a=sum(r[1] for r in rows)
 return dict(n=len(rows),manual=m,assisted=a,saving=1-a/m,mean_saving=statistics.mean(1-y/x for x,y in rows),faster=sum(y<x for x,y in rows))
def analysis():
 rows=[[73,1508,68,1520],[65,1735,79,1918]]
 times=[[1094,482],[689,570],[1055,466],[555,531],[897,416],[621,887],[768,301],[629,408]]
 confusion=[[1007,3,997,3],[1001,4,996,9],[980,32,968,30],[697,6,994,313],[950,361,639,60],[790,9,991,220],[991,21,979,19],[977,6,994,33],[580,374,626,430],[564,413,587,446],[923,827,173,87],[941,208,792,69]]
 printed=[[99.70,99.70,99.70],[99.60,99.11,99.35],[96.84,97.03,96.92],[99.15,69.01,84.13],[72.46,94.06,79.05],[98.87,78.22,88.61],[97.92,98.12,98.01],[99.39,96.73,98.06],[60.80,57.43,60],[57.73,55.84,57.26],[52.74,91.39,54.53],[81.9,93.17,86.22]]
 metrics=[[round(100*t/(t+f),2),round(100*t/(t+m),2),round(100*(t+n)/(t+f+n+m),2)] for t,f,n,m in confusion]
 assert metrics==printed
 return dict(terms=terms,record_map=mapdata(),generic_clicks=meta(rows),sent_sensitivity=meta([rows[0],[65,2165,79,2166]]),personalized_check=dict(clicks=330,sent=3310,delivered=3177,printed_pct=10.0),
 triage=dict(seconds=times,overall=elapsed(times),manual_first=elapsed(times[::2]),assisted_first=elapsed(times[1::2]),omit_one=[elapsed(times[:i]+times[i+1:])['saving'] for i in range(8)]),
 chatspam=dict(table2_TP_FP_TN_FN=confusion,recalculated_PRAcc=metrics,precision_by_assumed_prevalence={str(p):(p*1007/1010)/(p*1007/1010+(1-p)*3/1000) for p in [.0001,.001,.01,.05,.1,.5]}))
def audit():
 rows=read('audit.csv')
 rr=read('register.csv')
 ids=[r['ordinal'] for y in ('2024','2025','2026') for r in sorted([r for r in rr if r['year']==y],key=lambda r:hashlib.sha256(('SKR-010-v1|'+r['openalex']).encode()).hexdigest())[:30]]
 assert [r['ordinal'] for r in rows]==ids and len(set(ids))==90
 keys=['luna','terra','sol']
 assert all(r[k] in list('HSMOX') for k in keys+['final'] for r in rows)
 pairs={a+'_'+b:sum(r[a]==r[b] for r in rows) for a,b in [('luna','terra'),('terra','sol'),('luna','sol')]}
 pbar=sum(pairs.values())/270
 pe=sum((sum(r[k]==tag for r in rows for k in keys)/270)**2 for tag in 'HSMOX')
 return dict(n=len(rows),by_reader={k:dict(Counter(r[k] for r in rows)) for k in keys+['final']},agreement=pairs,unanimous=sum(len(set(r[k] for k in keys))==1 for r in rows),fleiss_kappa=(pbar-pe)/(1-pe))
if __name__=='__main__':
 import sys
 if '--tag' in sys.argv:tag()
 output=dict(study='SKR-010',title='Who Checks the Answer?',version='1.0.0',as_of='2026-12-27',
 methods={'unit':'OpenAlex records, English filter, titles and indexed abstracts. Three equal year samples of 300. Remove probable duplicates before hash draw. Terms overlap and do not measure study methods.',
 'register':'https://sentinel-keep-cybersecurity.cyberjon.chatgpt.site/research/SKR-010-Register.csv',
 'code':'https://github.com/CyberJon96/sentinel-keep-labs/tree/main/studies/SKR-010',
 'models':['GPT-6 Luna','GPT-6.1 Terra','GPT-6.2 Sol'],
 'audit':'90 records, 30/year. X outside scope, H observed task, S self-report or other people data, M technical test, O other. Lead AI adjudication after independent passes. Agreement is not accuracy.',
 'synthesis':'Post hoc targeted meta-analysis, generic arm only. Rows are Bethany Table 2 then Czybik Table 2. Each has [AI clicks, AI recipients, manual clicks, manual recipients]. Approximate normal 95% CI for log risk ratio using inverse sampling variance. Conditional on fixed messages. Sensitivity uses sent counts for Czybik only.',
 'timing':'Banstola Table I, [manual, assisted] seconds. Odd-numbered tickets manual first. Saving = 1 minus ratio of sums.',
 'detector':'Koide arXiv v2 Table 2, published row order. Precision scenarios hold observed sensitivity and false-positive rate fixed.'},
 sources=json.load(open('sources.json')),audit=audit(),**analysis())
 print(output['audit'])
 Path('SKR-010-Methods.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
