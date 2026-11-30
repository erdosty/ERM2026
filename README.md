# ERM2026

Experimental Retina Models review (2026): PubMed bibliometric analysis of preclinical models for retinal disease research, 2000 to 2025

Preclinical development of intravitreal (IVT) therapies for retinal diseases depends on a chain of models: animal (in vivo) models, ex vivo tissue explants, in vitro cell-based systems and in silico simulations. Over the last two decades, in vitro systems have diversified from 2D monolayer cultures toward 3D platforms such as retinal organoids, scaffold-based and bioprinted constructs, microfluidic devices and retina-on-a-chip systems. This repository contains the PubMed queries, code and data used to quantify how these model types have developed between 2000 and 2025, overall and across four major retinal diseases: age-related macular degeneration (AMD), diabetic retinopathy (DR), glaucoma and inherited retinal diseases (IRD). The analysis supports the review *Opportunities and challenges in platform building for the development of intravitreal treatments of retinal diseases*.

![PubMed trends of preclinical retinal models](results/Fig_PubMed_model_trends_2x2.png)

**(A)** In vivo, in vitro, ex vivo and in silico studies. **(B)** In vitro 2D culture vs 3D models (sum of six types). **(C)** 3D in vitro model types. **(D)** In vitro studies per retinal disease. Markers: yearly PubMed counts; lines: 3-year centered rolling mean.

## Repository contents

| Path | Content |
|---|---|
| `queries.py` | All 15 PubMed queries (MeSH and title/abstract terms) |
| `fetch_counts.py` | Retrieves yearly counts through NCBI E-utilities |
| `make_figure.py` | Builds the 2 x 2 figure and the summary table |
| `ERM2026.ipynb` | Jupyter notebook running the full workflow step by step |
| `data/pubmed_counts_2000_2025.csv` | Yearly counts used for the published figure (retrieved 4 November 2026) |
| `data/pubmed_queries.csv` | Query table (Supplementary Table) |
| `results/` | Figure (PNG 600 dpi, PDF, SVG) and summary statistics |
| `docs/Supplementary_Methods.md` | Methods text with references |

## Usage

```bash
git clone https://github.com/erdosty/ERM2026.git
cd ERM2026
pip install -r requirements.txt

python make_figure.py                 # reproduce the figure from the stored data
python queries.py                     # print all queries
python fetch_counts.py                # optional: re-query PubMed (390 requests)
python make_figure.py --data data/pubmed_counts_refetched.csv --outdir results_refetched
```

Or open `ERM2026.ipynb` in JupyterLab. Setting the environment variables `NCBI_API_KEY` and `NCBI_EMAIL` is recommended for re-fetching ([NCBI E-utilities guidelines](https://www.ncbi.nlm.nih.gov/books/NBK25497/)).

## Notes on interpretation

- Categories overlap (one record can match several model types), so counts are not additive.
- Classification is keyword based and not manually validated; reviews and other uses of a term are included.
- `[dp]` matches both electronic and print publication dates, so a record can count in two consecutive years.
- Since 2022, NLM assigns MeSH terms by automated indexing. MeSH-dependent series, most clearly 2D culture, dip in 2022 to 2023.
- PubMed counts change as indexing progresses; re-fetched counts will differ slightly from the stored snapshot.

## License

This work is licensed under a Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International License. See `LICENSE`.

## Contact

Erdost Yildiz, Max Delbrück Center for Molecular Medicine (MDC), Berlin Institute for Medical Systems Biology (BIMSB), Berlin, Germany
