"""Régénère data/tables.json et data/tables.js depuis les PDF placés dans le dossier pdf/.
Usage (depuis la racine du projet) : python scripts/extract_tables.py
Prérequis : poppler (commande pdftotext)."""
import re, json, subprocess
import os
from ins_parse import num, parse, pages
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=os.path.join(ROOT,'pdf','annuaire_statistique_ins_2020_2024_vf.pdf')
C=os.path.join(ROOT,'pdf','cna_definitifs_2022_revises_2016_2021_VF.pdf')
cna=parse(pages(C,29,43),r'Tableau annexe\s*(\d+)\s*:\s*(.*)')
out=[]
SRC_C='INS — Comptes économiques de la Nation, déc. 2025 (définitifs 2022, révisés 2016-2021)'
VC='Série révisée'
pg={0:13,1:14,2:15,3:17,4:19,5:20,6:21,7:22,8:23,9:24,10:25,11:26,12:27}
for t in cna:
    i=int(t['id']);u='en millions de FCFA' if 'millions' in t['title'] else ('en %' if '%' in t['title'] else 'voir libellés')
    out.append({'id':'C%02d'%i,'t':'Annexe %d — %s'%(i,re.sub(r'\s*\(.*?\)\s*$','',t['title'])),'src':SRC_C,'page':'p. %d'%pg[i],'unit':u,'vint':'CNA déc. 2025','years':t['years'],'rows':t['rows']})
RA="INS — Annuaire statistique 2020-2024 (éd. 2025)"
cap=re.compile(r'^(?:Tableau\.?\s*)(\d+\.\d+(?:\.[a-z])?)\.?\s*:?\s*(.*)')
for p in (128,131,136,151,152,153,156,166):
    tx=subprocess.run(['pdftotext','-layout','-f',str(p),'-l',str(p),A,'-'],capture_output=True,text=True).stdout
    cur=None;last='';sec=None
    for ln in tx.split('\n'):
        s=ln.strip()
        if not s: continue
        m=cap.match(s)
        if m and 'suite' not in m.group(2)[:0]:
            cur={'id':'A'+m.group(1).replace('.',''),'t':'Tableau '+m.group(1)+' — '+m.group(2).strip(' :'),'src':RA,'page':'p. %d'%p,'unit':'','vint':'Annuaire (série révisée 2015-2022, provisoire 2023-2024)','years':['2020','2021','2022','2023','2024'],'rows':[]}
            out.append(cur);sec=None;continue
        if cur is None: continue
        parts=re.split(r'\s{2,}',s)
        if re.match(r'^(Unité|En millions|Valeurs en)',s): cur['unit']=s.replace('Unité :','').strip();continue
        if re.match(r'^(Source|Série|NB|r=|\*|de révision|modifiées|Institut|ANNAIRE)',s): continue
        if len(parts)==1:
            if s.isupper() and len(s)>5: sec=s.title()
            elif not s.startswith('Fonctions'): last=s
            continue
        vals=[];k=len(parts)
        while k>1 and len(vals)<5 and num(parts[k-1])!='ERR':
            vals.insert(0,num(parts[k-1]));k-=1
        if len(vals)<5: continue
        lab=parts[0]
        if all(num(x)!='ERR' for x in parts) and len(parts)==5: lab=last
        unit=parts[1] if k>=2 and num(parts[1])=='ERR' else ''
        cur['rows'].append({'l':lab,'v':vals,'u':unit,'s':sec,'lvl':0})
m={}
for t in list(out):
    if t['id'] in m and t['id'].startswith('A'): m[t['id']]['rows']+=t['rows'];out.remove(t)
    else: m[t['id']]=t
out=[t for t in out if t['rows']]
# TOFE solde calculé
for t in out:
    if t['id']=='A1801':
        t['unit']='milliards FCFA (le tableau indique « millions » à tort)'
        r=lambda l:[x for x in t['rows'] if x['l'].startswith(l)][0]['v']
        t['rows']=[x for x in t['rows'] if not x['l'].startswith('Solde global (base engagement')];a=r('Recettes totales');b=r('Dépenses totales et prêts');t['rows'].append({'l':'Solde global calculé (recettes − dépenses)','v':[round(x-y,2) for x,y in zip(a,b)],'u':'','s':None,'lvl':0})
    if t['id']=='A1901': t['unit']='millions FCFA (valeurs) ; 1000 t (quantités)'
txt=json.dumps(out,ensure_ascii=False);open(os.path.join(ROOT,'data','tables.json'),'w').write(txt);open(os.path.join(ROOT,'data','tables.js'),'w').write('window.TABLES='+txt+';\n')
for t in out: print(t['id'],len(t['rows']),t['t'][:55])
r=[x for x in out if x['id']=='A1801'][0]['rows'];print([ (x['l'][:20],x['v']) for x in r if x['l'].startswith(('Solde','Recettes tot'))])
