"""
PubMed query definitions for ERM2026.

Every query is combined with a single publication year at run time:
    f"({query}) AND {year}[dp]"   for year in 2000 to 2025.

Field tags: [MeSH] = Medical Subject Heading (exploded by default),
[MeSH:NoExp] = not exploded, [tiab] = title/abstract. All queries stay within
20 Boolean operators (including the year AND).
"""

YEARS = list(range(2000, 2026))

# =============================================================================
# 1. Retina scope (panels A to C)
# =============================================================================
SCOPE = ('("Retina"[MeSH] OR "Retinal Diseases"[MeSH] OR "Glaucoma"[MeSH] '
         'OR retina[tiab] OR retinal[tiab])')

# =============================================================================
# 2. Model-type blocks
# =============================================================================
IN_VIVO = ('("in vivo"[tiab] OR "animal model"[tiab] OR "animal models"[tiab] OR "mouse model"[tiab] '
           'OR "rat model"[tiab] OR "Disease Models, Animal"[MeSH]) AND "Animals"[MeSH:NoExp]')
IN_VITRO = ('("in vitro"[tiab] OR "cell culture"[tiab] OR "cultured cells"[tiab] OR "cell line"[tiab] '
            'OR "cell lines"[tiab] OR organoid[tiab] OR organoids[tiab] OR "ARPE-19"[tiab] '
            'OR "induced pluripotent"[tiab] OR "Cells, Cultured"[MeSH] OR "Cell Line"[MeSH])')
EX_VIVO = ('("ex vivo"[tiab] OR explant[tiab] OR explants[tiab] OR "organ culture"[tiab] OR organotypic[tiab] '
           'OR enucleated[tiab] OR "donor eyes"[tiab] OR postmortem[tiab] OR "post-mortem"[tiab] '
           'OR "Organ Culture Techniques"[MeSH])')
IN_SILICO = ('("Computer Simulation"[MeSH] OR "in silico"[tiab] OR "computational model*"[tiab] '
             'OR "mathematical model*"[tiab] OR "computational fluid dynamics"[tiab] OR "finite element"[tiab] '
             'OR "pharmacokinetic model*"[tiab] OR "molecular docking"[tiab])')

# Panel A: preclinical model types
Q_A = {
    "In vivo":   f"{SCOPE} AND {IN_VIVO}",
    "In vitro":  f"{SCOPE} AND {IN_VITRO}",
    "Ex vivo":   f"{SCOPE} AND {EX_VIVO}",
    "In silico": f"{SCOPE} AND {IN_SILICO}",
}

# =============================================================================
# 3. In vitro model types (panels B and C)
# =============================================================================
THREE_D_EXCL = ('(organoid*[tiab] OR spheroid*[tiab] OR "3D"[tiab] OR "three-dimensional"[tiab] '
                'OR microfluidic*[tiab] OR scaffold*[tiab])')
OOC = ('("organ-on-a-chip"[tiab] OR "organ-on-chip"[tiab] OR "organs-on-chips"[tiab] OR "organs-on-a-chip"[tiab] '
       'OR "retina-on-a-chip"[tiab] OR "retina-on-chip"[tiab] OR "eye-on-a-chip"[tiab] '
       'OR microphysiological[tiab] OR "tissue chip"[tiab] OR "tissue chips"[tiab])')
OOC_EXCL = ('("organ-on-a-chip"[tiab] OR "organ-on-chip"[tiab] OR "organs-on-chips"[tiab] '
            'OR "retina-on-a-chip"[tiab] OR microphysiological[tiab])')

Q_BC = {
    "2D culture": (f'{SCOPE} AND ("Cells, Cultured"[MeSH] OR "Cell Line"[MeSH] OR monolayer[tiab] '
                   f'OR "cell culture"[tiab] OR "cell line"[tiab] OR "cell lines"[tiab] OR "cultured cells"[tiab] '
                   f'OR transwell[tiab]) NOT {THREE_D_EXCL}'),
    "Spheroids": f'{SCOPE} AND (spheroid*[tiab] OR "Spheroids, Cellular"[MeSH] OR neurosphere*[tiab])',
    "Organoids": f'{SCOPE} AND (organoid*[tiab] OR "Organoids"[MeSH])',
    "Scaffold-based": (f'{SCOPE} AND ("Tissue Scaffolds"[MeSH] OR scaffold*[tiab] OR hydrogel*[tiab]) '
                       f'AND ("Cells, Cultured"[MeSH] OR "cell culture"[tiab] OR "Tissue Engineering"[MeSH] '
                       f'OR "3D culture"[tiab] OR "three-dimensional culture"[tiab] OR "in vitro model"[tiab])'),
    "3D (bio)printed": (f'{SCOPE} AND (bioprint*[tiab] OR "Bioprinting"[MeSH] OR (("Printing, Three-Dimensional"[MeSH] '
                        f'OR "3D printing"[tiab] OR "3D-printed"[tiab] OR "3D printed"[tiab]) AND (cell[tiab] OR cells[tiab])))'),
    "Microfluidic": (f'{SCOPE} AND ("Microfluidics"[MeSH] OR microfluidic*[tiab] OR "Lab-On-A-Chip Devices"[MeSH]) '
                     f'AND (cell[tiab] OR cells[tiab] OR culture*[tiab]) NOT {OOC_EXCL}'),
    "Organ-on-a-chip": f'{SCOPE} AND {OOC}',
}
THREE_D = ["Organoids", "Scaffold-based", "Spheroids", "3D (bio)printed", "Microfluidic", "Organ-on-a-chip"]

# =============================================================================
# 4. In vitro studies per retinal disease (panel D); no retina scope needed
# =============================================================================
DISEASES = {
    "AMD": '"Macular Degeneration"[MeSH]',
    "DR": '"Diabetic Retinopathy"[MeSH]',
    "Glaucoma": '"Glaucoma"[MeSH]',
    "IRD": ('("Retinal Dystrophies"[MeSH] OR "Retinitis Pigmentosa"[MeSH] OR "Leber Congenital Amaurosis"[MeSH] '
            'OR "Stargardt Disease"[MeSH] OR "Choroideremia"[MeSH])'),
}
Q_D = {d: f"{q} AND {IN_VITRO}" for d, q in DISEASES.items()}

# =============================================================================
# 5. All queries, keyed by data column name
# =============================================================================
PANELS = {"A": Q_A, "B/C": Q_BC, "D": Q_D}
ALL_QUERIES = {**Q_A, **Q_BC, **Q_D}


def n_operators(q: str) -> int:
    """Boolean operators in a query, including the year AND (limit 20)."""
    return sum(q.count(f" {op} ") for op in ("AND", "OR", "NOT")) + 1


def query_table():
    """Rows (panel, series, operators, query) for the supplementary query table."""
    return [(p, k, n_operators(q), q) for p, d in PANELS.items() for k, q in d.items()]


if __name__ == "__main__":
    for p, k, n, q in query_table():
        print(f"[{p}] {k} ({n} operators)\n  {q}\n")
