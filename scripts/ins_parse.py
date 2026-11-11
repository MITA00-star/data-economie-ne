"""Lecture des tableaux des PDF de l'INS (texte en colonnes via pdftotext -layout)."""
import re, json, subprocess
def pages(pdf,a,b):
    return [subprocess.run(['pdftotext','-layout','-f',str(i),'-l',str(i),pdf,'-'],capture_output=True,text=True).stdout for i in range(a,b+1)]
def num(s):
    s=s.strip().replace('\u00a0',' ')
    if s in('','-','…','...'): return None
    try: return float(s.replace(' ','').replace(',','.'))
    except: return 'ERR'
def parse(pgs, titlere):
    T=[];cur=None;sec=None;last=''
    for tx in pgs:
        for ln in tx.split('\n'):
            m=re.search(titlere,ln)
            if m:
                cur={'id':m.group(1),'title':m.group(2).strip(),'years':None,'rows':[]};T.append(cur);sec=None;continue
            if cur is None or not ln.strip(): continue
            if re.search(r'COMPTES ECONOMIQUES|DECEMBRE|Source\s*:|Institut National',ln): continue
            ind=len(ln)-len(ln.lstrip()); parts=re.split(r'\s{2,}',ln.strip())
            if parts[0].startswith('Libell') and len(parts)>1:
                ys=[p for p in parts[1:] if re.fullmatch(r'20\d\d',p)]
                if ys: cur['years']=ys
                continue
            if cur['years'] and len(parts)==len(cur['years']) and all(num(p) not in (None,'ERR') for p in parts):
                cur['rows'].append({'l':last,'v':[num(p) for p in parts],'lvl':0,'s':sec});continue
            if len(parts)>1:
                mm=re.match(r'^(.*?[^\d\s,.\-])(-?\d[\d ]*(?:,\d+)?)$',parts[0])
                if mm and len(parts)==len(cur['years'] or []) : parts=[mm.group(1),mm.group(2)]+parts[1:]
            vals=[num(p) for p in parts[1:]]
            if len(parts)>=2 and cur['years'] and len(vals)==len(cur['years']) and 'ERR' not in vals:
                cur['rows'].append({'l':parts[0],'v':vals,'lvl':1 if ind>8 else 0,'s':sec})
            elif len(parts)==1:
                t=parts[0]
                if not t.isupper() and t[0].isupper(): last=t
                if t.isupper() and len(t)>6: sec=t.title()
                elif cur['rows'] and t[0].islower(): cur['rows'][-1]['l']+=' '+t
    return T
