"""Render a four-page vector graphical introduction from the evidence ledgers."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

WIDTH, HEIGHT = 612, 792
ROOT = Path(__file__).resolve().parent

NAVY = "#0b2032"
NIGHT = "#102d43"
INK = "#183448"
MUTE = "#4b6170"
TEAL = "#156579"
AQUA = "#8ddbd9"
PALE = "#e7f4f4"
PANEL = "#f1f6f7"
BORDER = "#c7d8df"
WHITE = "#f9fcfd"
SLATE = "#b9cbd6"
GOLD = "#f3b56d"

SOURCES = {
    "carbon": ("WASP-39 b carbon dioxide", "https://doi.org/10.1038/s41586-022-05269-w"),
    "eclipse": ("Greene et al. 2023", "https://doi.org/10.1038/s41586-023-05951-7"),
    "two_bands": ("Ducrot et al. 2025", "https://doi.org/10.1038/s41550-024-02428-z"),
    "phase": ("Gillon et al. 2026", "https://doi.org/10.1038/s41550-026-02806-9"),
    "gj_phase": ("Kempton et al. 2023", "https://doi.org/10.1038/s41586-023-06159-5"),
    "companion": ("Miles et al. 2023", "https://doi.org/10.3847/2041-8213/acb04a"),
    "miri": ("Madhusudhan et al. 2025", "https://doi.org/10.3847/2041-8213/adc1c8"),
    "joint": ("Luque et al. 2025", "https://doi.org/10.1051/0004-6361/202555580"),
    "noise": ("Stevenson et al. 2025", "https://doi.org/10.3847/1538-3881/ae0338"),
    "more_visits": ("Hu et al. arXiv v2", "https://arxiv.org/abs/2507.12622v2"),
    "archive": ("Archive methods", "https://doi.org/10.3847/PSJ/ade3c2"),
    "archive_service": ("NASA archive service DOI", "https://doi.org/10.26133/NEA36"),
}


def register_fonts():
    for name, pattern in (
        ("Body", "DejaVu Sans:style=Book"),
        ("Bold", "DejaVu Sans:style=Bold"),
        ("Display", "DejaVu Serif:style=Bold"),
    ):
        filename = subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True, timeout=10)
        pdfmetrics.registerFont(TTFont(name, filename))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold", italic="Body", boldItalic="Bold")


def box(c, x, y, w, h, fill, border=None, radius=0):
    c.setFillColor(HexColor(fill))
    if border:
        c.setStrokeColor(HexColor(border))
        c.setLineWidth(.7)
    c.roundRect(x, HEIGHT-y-h, w, h, radius, fill=1, stroke=int(bool(border)))


def line(c, x1, y1, x2, y2, color=BORDER, weight=.8):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.line(x1, HEIGHT-y1, x2, HEIGHT-y2)


def dot(c, x, y, r, color, border=None, weight=.8):
    c.setFillColor(HexColor(color))
    if border:
        c.setStrokeColor(HexColor(border))
        c.setLineWidth(weight)
    c.circle(x, HEIGHT-y, r, stroke=int(bool(border)), fill=1)


def text(c, x, top, value, width, size=12, leading=None, color=INK, font="Body"):
    style = ParagraphStyle("text", fontName=font, textColor=HexColor(color),
                           fontSize=size, leading=leading or size*1.32, splitLongWords=False)
    paragraph = Paragraph(value, style)
    _, height = paragraph.wrap(width, HEIGHT-top)
    if top + height > HEIGHT-16:
        raise ValueError(f"Text exceeds page: {value[:70]}")
    paragraph.drawOn(c, x, HEIGHT-top-height)
    return height


def cite(c, x, top, name, *, label=None, dark=False, size=9):
    source_label, url = SOURCES[name]
    caption = label or source_label
    color = AQUA if dark else TEAL
    width = pdfmetrics.stringWidth(caption, "Bold", size)
    baseline = HEIGHT-top-size
    c.setFont("Bold",size)
    c.setFillColor(HexColor(color))
    c.drawString(x,baseline,caption)
    line(c,x,top+size+2,x+width,top+size+2,color,.35)
    c.linkURL(url,(x,baseline-3,x+width,baseline+size+3),relative=0,thickness=0)
    return width


def title(c, short, heading, intro, *, intro_top=115):
    box(c, 0, 0, WIDTH, HEIGHT, WHITE)
    box(c, 0, 0, WIDTH, 8, TEAL)
    text(c,42,35,short,525,10,12,TEAL,"Bold")
    text(c,42,63,heading,531,30,34,INK,"Display")
    text(c,42,intro_top,intro,525,11.3,15.4,MUTE)


def footer(c, page, left, *, dark=False):
    line(c,42,752,570,752,"#466170" if dark else BORDER)
    text(c,42,761,left,475,8.4,10,SLATE if dark else MUTE)
    text(c,552,759,str(page),23,10,12,AQUA if dark else TEAL,"Bold")


def planet(c):
    # Outlined orbital path supplies schematic context. The shaded disk is illustrative.
    for offset, color in ((0,"#21415a"),(11,"#2d5166"),(20,"#36596a")):
        c.saveState()
        c.translate(315,HEIGHT-388)
        c.rotate(13)
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(.65)
        c.ellipse(-220-offset,-42-offset/4,220+offset,42+offset/4,fill=0,stroke=1)
        c.restoreState()
    for x, y, size in [(72,332,1.1),(110,304,.9),(161,346,1.2),(219,303,.8),(428,293,.7),
                       (506,306,1.5),(546,363,.8),(462,448,1.2),(528,478,1.0),(65,477,.8),
                       (204,469,1.2),(230,475,.6),(370,498,.8),(397,303,.6),(106,402,.9)]:
        dot(c,x,y,size,"#9cbdcb")
    cx, cy, radius = 311, 394, 94
    for extension, color, weight in ((8,"#365d73",1),(4,"#76bcc0",1.6),(0,"#b0e8df",1.2)):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(weight)
        c.circle(cx,HEIGHT-cy,radius+extension,fill=0,stroke=1)
    c.saveState()
    area = c.beginPath()
    area.circle(cx, HEIGHT-cy, radius)
    c.clipPath(area,stroke=0,fill=0)
    c.radialGradient(cx-54,HEIGHT-cy+24,153,
                     [HexColor("#b9e3cc"),HexColor("#559aab"),HexColor("#244b63"),HexColor("#0d2032")],
                     positions=[0,.37,.69,1])
    for i in range(7):
        c.setStrokeColor(HexColor("#587f8e"))
        c.setLineWidth(.55)
        c.arc(cx-119,HEIGHT-cy-59+13*i,cx+126,HEIGHT-cy-9+13*i,197,141)
    c.restoreState()
    dot(c,119,429,9,GOLD)
    dot(c,119,429,4,"#f8d5ab")
    line(c,126,420,187,359,"#8cbdc4",.7)
    line(c,400,383,466,357,"#8cbdc4",.7)
    text(c,48,335,"Host-star<br/>light",103,8.6,11,SLATE,"Bold")
    text(c,468,338,"Atmospheric<br/>limb in view",99,8.6,11,SLATE,"Bold")
    text(c,44,501,"Illustrated observing geometry with exaggerated sizes.",521,8.5,11,SLATE)


def cover(c, stats):
    box(c,0,0,WIDTH,HEIGHT,NAVY)
    box(c,0,0,WIDTH,8,AQUA)
    text(c,43,38,"GRAPHICAL ABSTRACT    /    29 DECEMBER 2026",523,10,12,AQUA,"Bold")
    text(c,41,73,"What exoplanet<br/>spectra can establish",534,41,44,WHITE,"Display")
    text(c,44,181,"An observational evidence map from recorded signals to conditional conclusions.",521,17,23,SLATE)
    planet(c)
    line(c,43,526,569,526,"#416175")
    for i,(number,label) in enumerate((
        (stats["observational_works"],"core studies"),
        (530,"records re-examined"),
        (stats["body"]["verified"],"findings in Appendix B"),
    )):
        x=45+176*i
        text(c,x,541,str(number),170,29,34,WHITE,"Display")
        text(c,x,581,label,165,10.7,13.6,SLATE)
    box(c,42,612,528,105,NIGHT,None,6)
    cards = (
        ("Observe","A resolved CO₂ band","carbon","WASP-39 b study"),
        ("Interpret","Thermal phase limits","phase","TRAPPIST-1 study"),
        ("Compare","One MIRI visit, several analyses","joint","K2-18 b joint study"),
    )
    for i,(heading,body,ref,source_label) in enumerate(cards):
        x=55+175*i
        text(c,x,625,heading,164,10,13,AQUA,"Bold")
        text(c,x,643,body,152,11,14,WHITE)
        cite(c,x,690,ref,label=source_label,dark=True,size=8.4)
    footer(c,1,"Reviewed synthesis and companion archive bibliography",dark=True)
    c.showPage()


def coverage(c, stats):
    archive=stats["scope"]
    title(c,"SEARCH COVERAGE","What entered the review",
          "The archive inventory counts deposited products and citation labels. The scholarly ledger tracks which candidate records received an assessment.")
    boxes=[
        (f'{archive["projected_rows"]:,}',"archive file rows"),
        (str(archive["distinct_reference_bibcodes"]),"reference bibcodes"),
        (str(archive["distinct_target_names"]),"archive target labels"),
    ]
    for i,(value,label) in enumerate(boxes):
        x=42+179*i
        box(c,x,166,169,75,PANEL,None,5)
        text(c,x+11,176,value,149,25,31,TEAL,"Display")
        text(c,x+11,213,label,150,9.2,11.8,MUTE)
    text(c,42,264,"Archive products by observation type",525,15,19,INK,"Bold")
    for i,(key,label) in enumerate((
        ("Transmission","Transmission"),("Eclipse","Eclipse"),("Direct Imaging","Direct imaging"),
    )):
        y=299+i*44
        result=archive["spectrum_types"][key]
        text(c,42,y+1,label,120,10.5,13,INK,"Bold")
        w=295 * result["file_rows"] / max(row["file_rows"] for row in archive["spectrum_types"].values())
        box(c,169,y+1,w,12,[TEAL,"#487c91","#876849"][i],None,3)
        text(c,177+w,y-1,f'{result["file_rows"]:,} files',116,9.7,12,INK,"Bold")
        text(c,169,y+18,f'{result["bibcodes"]} bibcodes in this category',311,8.8,11,MUTE)
    text(c,42,436,"Bibcodes can occur in multiple observation types. File rows may share a paper or exposures.",
         525,9.2,12,MUTE)
    line(c,42,472,570,472)
    text(c,42,491,"Scholarly screening ledger",525,15,19,INK,"Bold")
    ledger=[
        (f'{stats["all_work_ids"]:,}',"All candidate and supplementary identities"),
        ("3,064","Incoming records screened in the second round"),
        (str(stats["observational_works"]),"Primary works in the core study map"),
    ]
    for i,(value,label) in enumerate(ledger):
        y=526+i*32
        if i%2==0:
            box(c,42,y-3,528,30,PANEL,None,3)
        text(c,54,y,value,78,13,16,TEAL,"Bold")
        text(c,130,y+1,label,400,11.3,14.5,INK)
    assoc=stats["archive_crosswalk"]
    matched=assoc["bibliographic_field_matches"]+assoc["arxiv_exact_matches"]
    counts=stats["round_counts"]
    text(c,42,635,
         f"{matched} core studies match archive labels. Of 530 further records, {stats['body']['verified']} have a source-located finding. Appendices B and D trace claims. Appendix C lists {stats['body']['unresolved']} access gaps.",
         528,10.0,13.5,MUTE)
    cite(c,42,699,"archive")
    cite(c,155,699,"archive_service")
    text(c,42,719,"Complete citation-level inventory and screening ledger accompany the paper.",528,9,12,MUTE)
    footer(c,2,"Search and archive provenance")
    c.showPage()


def miniature(c, kind, x, y):
    base_y=y+43
    line(c,x+14,base_y,x+109,base_y,"#b5c7ce",.7)
    dot(c,x+50,base_y,19,"#dfa256")
    if kind=="transit":
        dot(c,x+49,base_y,10,PALE,TEAL)
        dot(c,x+49,base_y,6,TEAL)
    elif kind=="eclipse":
        c.setStrokeColor(HexColor(TEAL))
        c.setDash(1,2)
        c.circle(x+52,HEIGHT-base_y,8,stroke=1,fill=0)
        c.setDash()
    elif kind=="phase":
        dot(c,x+90,base_y,8,TEAL)
        c.setFillColor(HexColor("#a4e0d9"))
        c.wedge(x+82,HEIGHT-base_y-8,x+98,HEIGHT-base_y+8,90,180,fill=1,stroke=0)
    else:
        dot(c,x+93,base_y+13,6,TEAL)
        line(c,x+82,base_y+30,x+105,base_y+30,TEAL,.7)
    text(c,x+79,y+22,"view →",60,7.2,9,MUTE)


def observing(c):
    title(c,"OBSERVING METHODS","Four ways to read a planet",
          "Each geometry measures a different projection of the system. These schematics show the source of the signal and the type of result it can support.")
    cards=[
        ("transit","Transit transmission","Compare starlight during transit with the unobscured star.",
         "WASP-39 b shows a 4.3 μm carbon dioxide band in NIRSpec PRISM data.", "carbon"),
        ("eclipse","Secondary eclipse","Measure the flux that disappears when the planet passes behind its host.",
         "TRAPPIST-1 b has detected dayside emission at 15 μm.", "eclipse"),
        ("phase","Thermal phase curve","Follow system brightness through varying views of the planet.",
         "GJ 1214 b’s mid-infrared emission constrains day–night brightness contrast.", "gj_phase"),
        ("direct","Direct spectroscopy","Separate companion light in angle from light from the host.",
         "VHS 1256–1257 b shows a silicate-cloud spectral feature.", "companion"),
    ]
    for i,(key,heading,observable,study,ref) in enumerate(cards):
        y=164+137*i
        box(c,42,y,528,122,PANEL,None,6)
        miniature(c,key,53,y+16)
        text(c,192,y+11,heading,360,15,18,INK,"Bold")
        text(c,192,y+33,observable,360,10.3,13.8,MUTE)
        text(c,192,y+67,study,360,10.5,14,INK)
        cite(c,192,y+103,ref,size=8.9)
    footer(c,3,"Schematics use exaggerated sizes and separations.")
    c.showPage()


def dataset_index(edition):
    studies={row["work_id"]: row for row in edition["studies"]}
    groups={}
    for claim in edition["claims"]:
        citation=studies[claim["work_id"]]["version_id"]
        groups.setdefault(citation,set()).update(token.strip() for token in claim["dataset_id"].split("|") if token.strip())
    return groups


def matrix(c, y, rows, columns, index):
    for j,(label,_) in enumerate(columns):
        text(c,241+j*106,y,label,100,9.0,11.7,TEAL,"Bold")
    for i,(label,version,source) in enumerate(rows):
        row=y+31+i*24
        if not i%2:
            box(c,42,row-3,528,24,PANEL,None,3)
        cite(c,50,row,source,label=label,size=8.8)
        for j,(_,dataset_ids) in enumerate(columns):
            x=274+j*106
            check=bool(set(dataset_ids) & index[version])
            box(c,x,row+1,12,12,TEAL if check else WHITE,None if check else BORDER,2)


def reuse(c, edition):
    title(c,"EVIDENCE REUSE","When papers share photons",
          "A filled cell records use of a named group of observations. Reanalyses test the effect of choices about calibration, noise and models. Additional visits can change the available evidence.")
    index=dataset_index(edition)
    text(c,42,171,"TRAPPIST-1 b and c",525,16,21,INK,"Bold")
    matrix(c,199,[
        ("Greene et al. · first eclipse","doi:10.1038/s41586-023-05951-7","eclipse"),
        ("Ducrot et al. · two bands","doi:10.1038/s41550-024-02428-z","two_bands"),
        ("Gillon et al. · phase curves","doi:10.1038/s41550-026-02806-9","phase"),
    ],[
        ("b 15 μm eclipse", ("trappist1b-miri-f1500w-gto1177",)),
        ("b 12.8 μm eclipse",("trappist1b-miri-f1280w-gto1279",)),
        ("b/c phase curves",("trappist1bc-miri-f1500w-go3077",)),
    ],index)
    text(c,42,317,"The first 15 μm visits appear in all three records. Gillon et al. used the published 12.8 μm eclipse depth in their model comparisons.",528,9.7,13,MUTE)
    line(c,42,360,570,360)
    text(c,42,380,"K2-18 b",528,16,21,INK,"Bold")
    matrix(c,409,[
        ("Madhusudhan et al. · MIRI","doi:10.3847/2041-8213/adc1c8","miri"),
        ("Luque et al. · joint fit","doi:10.1051/0004-6361/202555580","joint"),
        ("Stevenson et al. · noise","doi:10.3847/1538-3881/ae0338","noise"),
        ("Hu et al. · additional visits","arxiv:2507.12622v2","more_visits"),
    ],[
        ("Earlier near-IR",("k218b-niriss-soss-go2722-2023-06-01","k218b-nirspec-g395h-go2722-2023-01-20")),
        ("Shared MIRI visit",("k218b-miri-lrs-go2722-2024-04-25",)),
        ("New NIRSpec visits",("k218b-nirspec-g235h-g395h-go2372-2024-2025",)),
    ],index)
    box(c,42,550,12,12,TEAL,None,2)
    text(c,62,550,"Recorded use",122,8.8,11,MUTE)
    box(c,189,550,12,12,WHITE,BORDER,2)
    text(c,209,550,"No recorded use of this group",259,8.8,11,MUTE)
    box(c,42,597,528,101,PALE,None,5)
    text(c,55,611,"A disputed assignment",500,13.5,17,TEAL,"Bold")
    text(c,55,637,"A proposed sulfur-bearing attribution depends on analysis choices. Later NIRSpec visits strengthen methane and carbon dioxide evidence. The sulfur signal remains uncertain under flexible detector offsets.",497,10.3,14,INK)
    text(c,42,717,"Each column can gather multiple visits. The paper’s full matrix retains finer dataset groups.",528,8.8,12,MUTE)
    footer(c,4,"Two examples of study dependence")
    c.showPage()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--audit", default=ROOT.parent/"audit", type=Path)
    args = parser.parse_args()
    stats = json.loads((args.audit / "paper-summary.json").read_text())
    stats["body"]=json.loads((args.audit/"fulltext/summary.json").read_text())["all"]
    edition = json.loads((args.audit / "edition.json").read_text())
    register_fonts()
    canvas = Canvas(str(args.output), pagesize=(WIDTH, HEIGHT), pageCompression=1, invariant=1)
    canvas.setTitle("What exoplanet spectra can establish – graphical introduction")
    cover(canvas, stats)
    coverage(canvas, stats)
    observing(canvas)
    reuse(canvas, edition)
    canvas.save()


if __name__ == "__main__":
    main()
