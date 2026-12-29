"""Draw original paper figures and their companion source tables."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
AUDIT = ROOT.parent / "audit"
INK = "#152c3d"
TEAL = "#12646f"
PALE = "#d9ebed"
RUST = "#a24723"
SLATE = "#5c7385"
STAR = "#dfa446"

mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.8, "axes.labelcolor": INK,
    "text.color": INK, "axes.edgecolor": "#8db0b8", "xtick.color": INK, "ytick.color": INK,
    "axes.spines.right": False, "axes.spines.top": False, "svg.hashsalt": "exoplanet-paper-20261228",
    "svg.fonttype": "none", "figure.facecolor": "white", "pdf.fonttype": 42,
})


def save(figure, name: str) -> None:
    figure.savefig(OUT / f"{name}.svg", metadata={"Date": None}, bbox_inches="tight", pad_inches=0.08)
    figure.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    figure.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None},
                   bbox_inches="tight", pad_inches=0.08)
    plt.close(figure)


def write(name: str, columns: list[str], rows: list) -> None:
    with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(columns)
        writer.writerows(rows)


def geometry() -> None:
    fig, axes = plt.subplots(2, 2, figsize=(7.25, 3.55), layout="constrained")
    cards = (
        ("Transmission", "Light through the atmospheric limb", (.50, .40), False),
        ("Secondary eclipse", "Dayside light disappears behind the host", (.48, .43), True),
        ("Orbital phase", "Changing view of the bright hemisphere", (.28, .43), False),
        ("Direct spectroscopy", "Host light and companion light are separated", (.86, .36), False),
    )
    for ax, (title, note, planet, behind) in zip(axes.flat, cards, strict=True):
        ax.set(xlim=(0, 1.35), ylim=(0, .8), aspect="equal")
        ax.axis("off")
        ax.add_patch(Circle((.50,.42), .16, facecolor=STAR, edgecolor="#b98528", lw=.8, zorder=2))
        if title == "Transmission":
            ax.add_patch(Circle(planet, .087, facecolor=PALE, alpha=.72, edgecolor=TEAL, lw=1.1, zorder=3))
        if title in {"Orbital phase", "Direct spectroscopy"}:
            ax.plot([.2,.98],[.43,.43], color="#7a9ba5", linestyle="--", lw=.8, zorder=1)
        if behind:
            ax.add_patch(Circle(planet, .059, facecolor=INK, edgecolor=INK, lw=.8, ls=":", alpha=.48, zorder=3))
        else:
            ax.add_patch(Circle(planet, .055, facecolor=TEAL, edgecolor=INK, lw=.8, zorder=4))
        ax.annotate("", xy=(1.17,.42), xytext=(.96,.42), arrowprops={"arrowstyle":"-|>","color":INK,"lw":1.1})
        ax.text(1.2,.42,"view",va="center",size=8)
        ax.text(.02,.72,title,fontsize=10.4,fontweight="bold",ha="left")
        ax.text(.02,.12,note,size=8.4,ha="left")
    save(fig, "observing-geometries")


def coverage(stats: dict) -> None:
    archive = stats["scope"]["spectrum_types"]
    categories = ["Transmission", "Eclipse", "Direct Imaging"]
    colors = [TEAL, "#446c83", "#ac926e"]
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.35), layout="constrained",
                             gridspec_kw={"width_ratios": [1, 1.07]})
    ax = axes[0]
    values = [archive[k]["file_rows"] for k in categories]
    bars = ax.barh(["Transmission", "Eclipse", "Direct imaging"], values, color=colors)
    ax.bar_label(bars, [f"{n:,}" for n in values], padding=3, color=INK)
    ax.set(xlim=(0, 1240), xlabel="Archive file rows")
    ax.set_title("NASA archive by geometry", loc="left", weight="bold")
    ax.invert_yaxis()
    ax.spines.left.set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax = axes[1]
    pops = [("Candidate identities", stats["all_work_ids"]), ("Second pass", sum(stats["second_counts"].values())), ("Observational leads",stats["second_counts"]["observational"]),
            ("Included and cited", stats["cited_observational_works"])]
    labels, sizes = zip(*pops, strict=True)
    bars = ax.barh(labels, sizes, color=[SLATE, "#477d84", "#bd702c", TEAL])
    ax.bar_label(bars, [f"{n:,}" for n in sizes], padding=3, color=INK)
    ax.set(xlim=(0,max(sizes)*1.23), xlabel="Records or works, by stage")
    ax.set_title("Scholarly screening ledger", loc="left", weight="bold")
    ax.invert_yaxis()
    ax.spines.left.set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "coverage")
    write("coverage", ["panel", "category", "value", "unit"], [
        *(("catalogue", k, archive[k]["file_rows"], "spectrum-file rows") for k in categories),
        *(("catalogue", k, archive[k]["bibcodes"], "distinct bibcodes") for k in categories),
        *(("screening", k, n, {"Candidate identities":"provisional identities","Included and cited":"primary works"}.get(k,"incoming records")) for k, n in pops),
    ])


def instrument_systems(label: str) -> set[str]:
    text = label.lower()
    result = {
        group for group, identifiers in (
            ("JWST", ("jwst", "miri", "nircam", "nirspec", "niriss")),
            ("Hubble", ("hst", "hubble", "wfc3", "stis", "hubble/acs")),
            ("Spitzer", ("spitzer", "irac")),
            ("Ground-based", ("keck", "vlt", "magellan", "cfht", "hobby-eberly", "crires", "espresso", "harps", "fors2", "vlti")),
        )
        if any(name in text for name in identifiers)
    }
    return result or {"Other"}


def timeline(edition: dict) -> None:
    works = {row["work_id"]: row for row in edition["studies"]}
    by_system = defaultdict(set)
    for row in edition["claims"]:
        work = works[row["work_id"]]
        year = int((work["online_date"] or work["issue_date"])[:4])
        for system in instrument_systems(row["instrument"]):
            by_system[year, system].add(work["work_id"])
    groups = ["Ground-based", "Spitzer", "Hubble", "JWST", "Other"]
    groups = [label for label in groups if any(system == label for _, system in by_system)]
    fig, ax = plt.subplots(figsize=(7.4, 2.8), layout="constrained")
    palette = ["#a06737", "#626d94", "#2e7780", "#1c6170", "#7c8184"]
    for (year, group), papers in by_system.items():
        ax.scatter(year, groups.index(group), s=28*len(papers), color=palette[groups.index(group)],
                   alpha=.84, linewidth=.7, edgecolors="white", zorder=3)
    ax.set(yticks=list(range(len(groups))), yticklabels=groups, ylim=(-.5,len(groups)-.35),
           xticks=[2002,2006,2010,2014,2018,2022,2026], xlabel="Publication year used in this edition")
    ax.set_xlim(2001, 2027)
    ax.yaxis.grid(color="#dce7ea", zorder=0)
    ax.spines.left.set_visible(False)
    ax.tick_params(axis="y", length=0)
    for n in (1, 4, 10):
        ax.scatter([], [], color=SLATE, s=28*n, label=f"{n} work{'s' if n > 1 else ''}", alpha=.84)
    ax.legend(title="Marker area", loc="upper left", ncol=3, frameon=False, scatterpoints=1,
              borderpad=.2, handletextpad=.35, columnspacing=.95)
    save(fig, "timeline")
    write("timeline", ["year", "observing_system", "distinct_works", "work_ids"],
          [(y,g,len(ids),"|".join(sorted(ids))) for (y,g),ids in sorted(by_system.items())])


def reuse(edition: dict) -> None:
    chains = [
        ("TRAPPIST-1 b and c", [
            ("Greene et al. 2023", "10.1038/s41586-023-05951-7"),
            ("Zieba et al. 2023", "10.1038/s41586-023-06232-z"),
            ("Lim et al. 2023", "10.3847/2041-8213/acf7c4"),
            ("Ducrot et al. 2025", "10.1038/s41550-024-02428-z"),
            ("Gillon et al. 2026", "10.1038/s41550-026-02806-9"),
        ], [
            ("b 15 μm\neclipses", "trappist1b-miri-f1500w-gto1177"),
            ("b 12.8 μm\neclipses", "trappist1b-miri-f1280w-gto1279"),
            ("b NIRISS\ntransits", "trappist1b-niriss-soss-go2589"),
            ("c 15 μm\neclipses", "trappist1c-miri-f1500w-go2304"),
            ("b/c 15 μm\nphase curves", "trappist1bc-miri-f1500w-go3077"),
        ]),
        ("K2-18 b", [
            ("Tsiaras et al. 2019", "10.1038/s41550-019-0878-9"),
            ("Benneke et al. 2019", "10.3847/2041-8213/ab59dc"),
            ("Bézard et al. 2022", "10.1038/s41550-022-01678-z"),
            ("Madhusudhan et al. 2023", "10.3847/2041-8213/acf577"),
            ("Madhusudhan et al. 2025", "10.3847/2041-8213/adc1c8"),
            ("Schmidt et al. 2025", "10.3847/1538-3881/ae019a"),
            ("Luque et al. 2025", "10.1051/0004-6361/202555580"),
            ("Stevenson et al. 2025", "10.3847/1538-3881/ae0338"),
            ("Pica Ciamarra et al. 2026", "10.3847/2041-8213/ae5dcc"),
            ("Binet et al. 2026", "10.3847/2041-8213/ae8c2d"),
            ("Hu et al. v2 2026", "arxiv:2507.12622"),
        ], [
            ("Hubble\nGO13665/14682", "k218b-hst-wfc3-go13665-go14682"),
            ("NIRISS\nGO2722", "k218b-niriss-soss-go2722-2023-06-01"),
            ("NIRSpec\nGO2722", "k218b-nirspec-g395h-go2722-2023-01-20"),
            ("MIRI\nGO2722", "k218b-miri-lrs-go2722-2024-04-25"),
            ("NIRSpec\nGO2372", "k218b-nirspec-g235h-g395h-go2372-2024-2025"),
        ]),
        ("GJ 1132 b", [
            ("Diamond-Lowe et al. 2018", "10.3847/1538-3881/aac6dd"),
            ("Swain et al. 2021", "10.3847/1538-3881/abe879"),
            ("Libby-Roberts et al. 2022", "10.3847/1538-3881/ac75de"),
            ("May et al. 2023", "10.3847/2041-8213/ad054f"),
            ("Xue et al. 2024", "10.3847/2041-8213/ad72e9"),
            ("Bennett et al. 2025", "10.3847/1538-3881/adf198"),
        ], [
            ("Optical\nLDSS3C", "gj1132b-ldss3c-optical-five-transits"),
            ("Hubble\nWFC3", "gj1132b-hst-wfc3-transits"),
            ("NIRSpec\nG395H", "gj1132b-nirspec-g395h-two-visits"),
            ("MIRI\neclipse", "gj1132b-miri-lrs-dayside"),
            ("NIRSpec\nG395M", "gj1132b-nirspec-g395m-bennett"),
        ]),
    ]
    lookup = defaultdict(set)
    for row in edition["claims"]:
        identifier = row["doi"] or "arxiv:" + row["arxiv_id"].split("v")[0]
        lookup[identifier].update(value.strip() for value in row["dataset_id"].split("|") if value.strip())
    fig, axes = plt.subplots(3, 1, figsize=(7.05, 7.6), layout="constrained", gridspec_kw={"height_ratios":[5,11,6]})
    rows = []
    for ax, (title, studies, groups) in zip(axes, chains, strict=True):
        for i, (author, doi) in enumerate(studies):
            if doi not in lookup:
                raise ValueError(f"Missing dataset links for {doi}")
            for j, (label, group) in enumerate(groups):
                yes = group in lookup[doi]
                ax.scatter(j, i, marker="s", s=128, facecolors=TEAL if yes else "white",
                           edgecolors=TEAL if yes else "#c3d1d7", linewidths=.9)
                rows.append((title, author, doi, group, int(yes)))
        ax.set(xlim=(-.5,4.5), ylim=(len(studies)-.5, -.6), xticks=range(len(groups)),
               xticklabels=[name for name,_ in groups],yticks=range(len(studies)),
               yticklabels=[label for label,_ in studies])
        ax.set_title(title, loc="left", weight="bold")
        ax.tick_params(length=0, pad=5)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.legend(handles=[Line2D([],[],marker="s",color=TEAL,linestyle="None",label="Recorded use"),
                        Line2D([],[],marker="s",color="#c3d1d7",markerfacecolor="white",linestyle="None",label="No recorded use")],
               bbox_to_anchor=(.98,.99), loc="upper right", frameon=False, ncol=2, fontsize=8.0)
    save(fig, "reuse")
    write("reuse", ["system", "study", "doi_or_arxiv", "dataset_group", "recorded_use"], rows)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    edition = json.loads((AUDIT / "edition.json").read_text())
    geometry()
    coverage(json.loads((AUDIT / "paper-summary.json").read_text()))
    timeline(edition)
    reuse(edition)


if __name__ == "__main__":
    main()
