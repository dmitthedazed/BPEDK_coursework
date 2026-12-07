<div align="center">

# scripts

Site generator and processing of survey responses.

<p align="center"><a href="README.md">Українська</a> · <b>English</b></p>

</div>

[← Back to the repository root](../README.en.md)

## build_site.py

Generates the whole site in `website/`: home, corpus, 15 material pages, the paper, data, sources, 404 and redirects. Tale texts and the reference list live in `scripts/site/`; the figures are in the script itself (all from chapter III of the paper).

```sh
python3 scripts/build_site.py
```

## merge_data.py

Merges online responses (Excel) and paper questionnaires (CSV) into two CSV files: one for educators and one for parents.

The codebook comes from `generate_forms.gs`: educator form N (1–18) and parent form N (1–27) map to a pair of materials [T, V].

```sh
pip install openpyxl
python3 scripts/merge_data.py
```

> [!NOTE]
> The script looks for its inputs next to itself: `Вихователі.xlsx`, `Батьки.xlsx`, `responses_educators(2).csv`, `responses_parents(1).csv`. The raw inputs aren't in the repository. The merged, anonymised results are published in [`website/data/`](../website/data/).
