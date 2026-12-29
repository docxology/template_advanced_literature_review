"""Render the archive reference register from the audited file-level census."""
import csv
import html
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
output = Path(sys.argv[1])
with (root / "rendered/archive-citation-analysis.csv").open(newline="") as stream:
    rows = list(csv.DictReader(stream))
with (root / "audit/coverage/archive-projection.csv").open(newline="") as stream:
    files = list(csv.DictReader(stream))
assert {r["archive_bibcode"] for r in rows} == {f["bibcode"] for f in files}
assert len(rows) == 517 and len(files) == 1898
assert sum(bool(r["verified_dois"]) for r in rows) == json.loads((root/"audit/archive-wide-analysis.json").read_text())["reviewed_archive_bibcode_matches"]
assert [rows[i-1]["archive_bibcode"] for i in (327,424,468)] == [
    "2022arXiv220811692T", "2024arXiv240815123W", "2025ApJ...983L..40M"]
assert {f["pl_name"] for f in files if f["bibcode"] == rows[467]["archive_bibcode"]} == {"K2-18 b"}

def latex(value):
    return "".join("\\"+c if c in "&%#_$" else c for c in value)

def fit(value, width):
    return r"\fitentry{%spt}{%s}" % (width, latex(value))

intro = ("Archive citations are ordered by bibcode. T, E and D count transmission, eclipse and direct-imaging files. "
         "A linked DOI marks a reviewed journal match. Select a bibcode for its archive reference.")
tex = [r"""\clearpage
\phantomsection
\addcontentsline{toc}{section}{Appendix A. Archive citations}
\begingroup
\newcommand{\fitentry}[2]{\sbox0{#2}\ifdim\wd0>#1\resizebox{#1}{!}{#2}\else#2\fi}
\sffamily\fontsize{9}{11}\selectfont
\setlength{\tabcolsep}{3pt}"""]
web = ['<section id="archive-register"><h1>Appendix A. Archive citations</h1>',f'<p>{intro}</p>',
       '<div style="overflow:auto"><table><thead><tr><th>ID</th><th>Citation</th><th>Bibcode</th><th>Targets</th><th>T</th><th>E</th><th>D</th><th>Review</th></tr></thead><tbody>']
for i, row in enumerate(rows):
    if i % 26 == 0:
        if i:
            tex.append(r"\end{tabular*}\clearpage")
        tex.extend([r"\noindent{\color{PaperTeal}\bfseries\Large Appendix A. Archive citations}\hfill A%03d to A%03d\par" % (i+1,min(i+26,len(rows))),
                    r"\vspace{6pt}"+intro+r"\par\vspace{12pt}",
                    r"\renewcommand{\arraystretch}{1.68}\noindent\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lll lrrrl@{}}",
                    r"\toprule ID & Citation & Bibcode & Target or count & T & E & D & Review \\ \midrule"])
    label = f"A{i+1:03}"
    code = row["archive_bibcode"]
    url = row["resolver_url"]
    author = html.unescape(row["archive_short_citation"]).replace("JWST Transiting Exoplanet Community ERS Team", "JWST ERS Team")
    targets = row["target_labels"].split(" | ")
    target = targets[0] if len(targets)==1 else f"{len(targets)} targets"
    counts = [row[k+"_rows"] for k in ("transmission","eclipse","direct_imaging")]
    doi = row["verified_dois"]
    review = r"\href{https://doi.org/%s}{DOI}" % doi if doi else ""
    tex.append(" & ".join([label,fit(author,119),r"\href{%s}{\texttt{%s}}" % (latex(url),latex(code)),
                           fit(target,81), *counts,review])+r" \\")
    link = f'<a href="https://doi.org/{doi}">DOI</a>' if doi else ""
    web.append(f'<tr id="{label}"><td>{label}</td><td>{html.escape(author)}</td><td><a href="{html.escape(url)}">{html.escape(code)}</a></td><td>{html.escape(row["target_labels"])}</td>'+
               ''.join(f'<td>{n}</td>' for n in counts)+f'<td>{link}</td></tr>')
tex.append(r"\bottomrule\end{tabular*}\endgroup")
web.append("</tbody></table></div></section>")
with (root/'reader/fulltext.csv').open(newline='') as f:
    results=list(csv.DictReader(f))
def safe(s):
    for a,b in [('~',' '),('^',''),('\\',''),('{',''),('}',''),(' ',' '),(' ',' '),('−','−'),('‐','-'),('￼',''),('⋅','·'),('≲','≤'),('≳','≥'),('⋆','*'),('ₚ','p'),('ₛ','s'),('⪆','≥'),('≃','≈')]:
        s=s.replace(a,b)
    return latex(' '.join(s.split()))
def href(url,text):
    return r'\href{'+latex(url)+'}{'+safe(text)+'}'
esc=html.escape
for code,outcome,title,desc in [
    ('B','verified','Source findings','Each S number identifies a screening record. Select the title for the citation and the locator for the source inspected. Repeated analyses and versions may share data.'),
    ('C','unresolved','Sources awaiting verification','The available text was insufficient for a finding. No quantitative result from these records enters the synthesis.')]:
    group=[r for r in results if r['status']==outcome]
    heading=f'Appendix {code}. {title}'
    tex.extend([r'\clearpage\phantomsection\addcontentsline{toc}{section}{'+heading+'}',r'\begingroup\sffamily\raggedright\fontsize{9}{11.1}\selectfont',
       r'\noindent{\color{PaperTeal}\bfseries\Large '+heading+r'}\par\vspace{6pt}'+desc+r'\par\vspace{6pt}'])
    web.append(f'<section id="appendix-{code.lower()}"><h1>{heading}</h1><p>{esc(desc)} <a href="../reader/fulltext.html">Search all 530 records</a></p>')
    for r in group:
        k=r['id']
        who=r['authors'].split('; ')[0]+(' et al.' if '; ' in r['authors'] else '')+' ('+r['year']+')'
        # Bilingual author fields already contain the same names in Latin script.
        who=' '.join(''.join(c for c in who if not 0x4e00<=ord(c)<=0x9fff).split())
        short=who+' · '+r['title']
        tex.extend([r'\par\noindent\begin{minipage}{\linewidth}\raggedright\setlength{\parskip}{1.4pt}\vspace{4pt}\hrule height .24pt\vspace{4pt}',
            r'{\bfseries\color{PaperTeal}'+k+r'}\quad '+href(r['source'],short)+r'\par',
            safe(r['claim'])+r'\par{\color[HTML]{425B65}'+safe(r['qualification'])+r'}\enspace '+href(r['checked_url'],r['locator'])+r'\par\vspace{3pt}\end{minipage}\par'])
        web.append(f'<div id="{k}" style="border-top:1px solid #bed1d6;padding:.85em 0"><strong>{k}</strong> · {esc(who)} · <a href="{esc(r["source"])}">{esc(r["title"])}</a><p>{esc(r["claim"])} <em>{esc(r["qualification"])}</em> <a href="{esc(r["checked_url"])}">{esc(r["locator"])}</a> · <a href="../reader/fulltext.html#{k}">Record</a></p></div>')
    tex.append(r'\endgroup')
    web.append('</section>')
with (root/'reader/claims.csv').open(newline='') as f:
    extra=[r for r in csv.DictReader(f) if r['category']!='source summary']
with (root/'reader/connections.csv').open(newline='') as f:
    connections=list(csv.DictReader(f))
heading='Appendix D. Additional claims and shared observations'
description='Record numbers link to Appendix B. Each new entry gives a source locator and a qualification. Group labels refer to source relationships. A paper can use several datasets and a group can cover only part of a paper.'
tex.extend([r'\clearpage\phantomsection\addcontentsline{toc}{section}{'+heading+'}',r'\begingroup\sffamily\raggedright\fontsize{9}{11.2}\selectfont',
 r'\noindent{\color{PaperTeal}\bfseries\Large '+heading+r'}\par\vspace{6pt}'+description+r'\par\vspace{6pt}'])
web.append(f'<section id="appendix-d"><h1>{heading}</h1><p>{description} <a href="../reader/claims.html">Search claims</a></p>')
def entry(k,top,main,detail):
    tex.extend([r'\par\noindent\begin{minipage}{\linewidth}\raggedright\setlength{\parskip}{1.3pt}\vspace{4pt}\hrule height .22pt\vspace{3pt}',
        r'{\bfseries\color{PaperTeal}'+safe(k)+r'}\quad '+top+r'\par',
        safe(main)+r'\par{\color[HTML]{425B65}'+detail+r'}\par\vspace{3pt}\end{minipage}\par'])
for r in connections:
    k=r['group']
    title=r['target']+' · '+r['relation']
    entry(k,safe(title),r['records'],safe(r['basis']))
    web.append(f'<p id="{k}"><a href="../reader/claims.html#{k}">{k} · {esc(title)}</a> · {esc(r["records"])}<br>{esc(r["basis"])}</p>')
for r in extra:
    k=r['claim_id']
    title=' · '.join([r['target'],r['instrument'],r['category']])
    entry(k,safe(title),r['claim'],safe(r['qualification'])+r'\enspace '+href(r['url'],r['locator']))
    web.append(f'<article id="{k}"><h3><a href="#{r["record"]}">{k}</a> · {esc(title)}</h3><p>{esc(r["claim"])} <em>{esc(r["qualification"])}</em> <a href="{esc(r["url"])}">{esc(r["locator"])}</a></p></article>')
tex.append(r'\endgroup')
web.append('</section>')

(output/"register.tex").write_text("\n".join(tex))
(output/"register.html").write_text("\n".join(web))
