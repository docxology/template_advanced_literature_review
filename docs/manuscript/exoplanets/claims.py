"""Build the claim table, observation crosswalk and offline reader from reviewed entries."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]
reader=root/'reader'
def table(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys())
        w.writeheader()
        w.writerows(rows)
def load(p):return json.loads(p.read_text())
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+chr(10))
from collections import Counter,defaultdict
from html import escape as esc
import hashlib, re, json
data=root/'audit/claims'
def inputs(name):
    for i,line in enumerate((data/name).read_text().splitlines(),1):
        if line.strip():
            parts=[s.strip() for s in line.split('|')]
            if not all(parts):raise ValueError((name,i))
            yield parts
sources={r['id']:r for r in table(reader/'fulltext.csv') if r['status']=='verified'}
assert len(sources)==467
links=defaultdict(list)
groups=[]
for i,(rel,members,target,basis) in enumerate(inputs('connections.psv'),1):
    ids=members.split()
    assert len(set(ids))==len(ids)>=2 and set(ids)<=sources.keys(),members
    row=dict(group='G%02d'%i,relation=rel,target=target,records=members,basis=basis)
    for k in ids:links[k].append(row)
    groups.append(row)
write(reader/'connections.csv',groups)
labels=['measurement','constraint','interpretation','null','method','systematic']
additions=defaultdict(list)
for file in ['early','middle','third','late']:
    for k,loc,target,instrument,category,claim,limit,obs,url in inputs(file+'.psv'):
        assert k in sources and category in labels and url.startswith('https://'),(k,category)
        additions[k].append(dict(locator=loc,target=target,instrument=instrument,category=category,claim=claim,qualification=limit,observation=obs,url=url))
rows=[]
coverage=[]
for k,r in sources.items():
    items=[dict(locator=r['locator'],target='',instrument='',category='source summary',claim=r['claim'],qualification=r['qualification'],observation='',url=r['checked_url'])]+additions[k]
    for j,row in enumerate(items):
        cid=k+'-'+str(j).zfill(2)
        rows.append(dict(claim_id=cid,record=k,**row,source_groups=' '.join(x['group'] for x in links[k]),citation='S0019' if '1110.5750' in row['url'] else k,doi=r['doi'] if '1110.5750' not in row['url'] else '10.1051/0004-6361/201015698e'))
    coverage.append(dict(record=k,added=len(items)-1,source_groups=rows[-1]['source_groups'],title=r['title'],source=r['checked_url']))
assert len(set(x['claim_id'] for x in rows))==len(rows)
assert len({(x['record'],x['claim']) for x in rows})==len(rows)
write(reader/'claims.csv',rows)
write(reader/'coverage.csv',coverage)
counts=Counter(a['category'] for a in rows)
stats=dict(source_records=len(sources),expanded=sum(x['added']>0 for x in coverage),added=len(rows)-len(sources),categories=counts,groups=len(groups),linked_records=sum(bool(g) for g in links.values()),summary_only=[x['record'] for x in coverage if not x['added']])
dump(data/'counts.json',stats)
print({k:v for k,v in stats.items() if k!='summary_only'})
# Local HTML contains no fetched assets and does not need fetch() on file URLs.
def a(url,text):
    return '<a href="'+esc(url)+'">'+esc(text)+'</a>'
def option(s):return '<option>'+esc(s)+'</option>'
cards=[]
for row in rows:
    k=row['record']
    r=sources[k]
    tag=row['category']
    groupnames=row['source_groups']
    who=r['authors'].split(';')[0]+' · '+r['year']
    cards.append(f"""<article id="{row['claim_id']}" data-kind="{tag}" data-record="{k}" data-groups="{groupnames}">
<header>{row['claim_id']} &nbsp;·&nbsp; {tag.upper()} &nbsp;·&nbsp; {esc(who)}</header>
<h2>{esc(row['target'] or r['title'])}</h2>
<div>{esc(row['instrument'])}</div>
<p>{esc(row['claim'])}</p><p class="limit">{esc(row['qualification'])}</p>
<div>{esc(row['observation'])}</div>
<footer>{a(row['url'],row['locator'])} · {a('fulltext.html#'+k,'Source record')} · {a(r['source'],r['title'])}</footer>
{' '.join(a('#'+g['group'],g['group']+' '+g['relation']) for g in links[k])}</article>""")
options=''.join(f'<option value="{g["group"]}">{g["group"]} · {esc(g["target"])} · {g["relation"]}</option>' for g in groups)
notes=''.join(f'<p id="{g["group"]}" hidden><b>{g["group"]} · {g["records"]}</b> {esc(g["basis"])}</p>' for g in groups)
template=(root/'source/claim-reader.html').read_text()
for key,value in dict(cards='\n'.join(cards),options=options,notes=notes,types=''.join(map(option,labels+['source summary'])),added=stats['added'],expanded=stats['expanded']).items():
    template=template.replace('@'+key+'@',str(value))
(reader/'claims.html').write_text(template)
for name in ['index','fulltext','screening']:
    path=reader/(name+'.html')
    s=path.read_text()
    if 'href="claims.html"' not in s:
        s=re.sub(r'(<body[^>]*>)',r'\1<nav style="padding:12px;text-align:center;background:white"><a style="color:#125867" href="claims.html">Explore claims and shared observations →</a></nav>',s,count=1)
    if name=='fulltext':
        for k in sources:
            if 'claims.html#'+k+'"' not in s:
                s=re.sub('(<article id="'+k+'"[^>]*>)',r'\1<a href="claims.html#'+k+'">Claim details</a>',s)
    path.write_text(s)
mp=reader/'reader-manifest.json'
m=load(mp)
ep=root/'audit/edition.json'
edition=load(ep)
for filename,group,field in [('evidence.csv','claims','claim_id'),('studies.csv','studies','work_id')]:
    frozen={r[field]:r for r in edition[group]}
    records=table(reader/filename)
    assert set(frozen)=={r[field] for r in records} and len(records)==len(frozen)
    for r in records:
        for k,v in frozen[r[field]].items():
            if k=='aliases':v=' | '.join(v)
            if k=='authors':v=json.dumps(v,ensure_ascii=False)
            if k in r:assert r[k]==v,(r[field],k)
m['edition_sha256']=hashlib.sha256(ep.read_bytes()).hexdigest()
for p in reader.iterdir():
    if p.is_file() and p!=mp and not p.name.startswith('.'):
        b=p.read_bytes()
        m['files'][p.name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
dump(mp,m)
