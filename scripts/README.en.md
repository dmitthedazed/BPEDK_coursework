<div align="center">

# scripts

Processing of survey responses.

<p align="center"><a href="README.md">Українська</a> · <b>English</b></p>

</div>

[← Back to the repository root](../README.en.md)

## merge_data.py

Merges online responses (Excel) and paper questionnaires (CSV) into two CSV files: one for educators and one for parents.

The codebook comes from `generate_forms.gs`: educator form N (1–18) and parent form N (1–27) map to a pair of materials [T, V].

```sh
pip install openpyxl
python3 scripts/merge_data.py
```

> [!WARNING]
> The input paths (`ONLINE_EDU`, `ONLINE_PAR`) are hard-coded in `merge_data.py`. Change them before running.
