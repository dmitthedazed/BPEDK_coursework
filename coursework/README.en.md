<div align="center">

# coursework

LaTeX sources of the coursework, questionnaires and supporting documents.

<p align="center"><a href="README.md">Українська</a> · <b>English</b></p>

</div>

[← Back to the repository root](../README.en.md)

## Layout

| Path | Contents |
|---|---|
| `TEX/thesis/coursework_main.tex` | main text of the coursework |
| `TEX/thesis/` | variants of the theory part: `coursework_theory_revised.tex`, `coursework_theory_short.tex`, `coursework_theory_humanized.tex`, `coursework_theory_revised_humanized.tex`, and the draft `coursework_draft_old.tex` |
| `TEX/surveys/` | questionnaires for educators and parents (several versions) |
| `TEX/generate_forms.gs` | Google Apps Script that creates 45 forms, 18 for educators and 27 for parents |
| `TEX/resources/` | preamble, fonts, logos, material covers, QR codes |
| `TEX/theory_revision_plan.md` | plan for revising the theory chapter |
| `docs/` | methodological recommendations and coursework regulations (PDF) |

## Building

The documents use `fontspec` and the Times New Roman font, so XeLaTeX or LuaLaTeX is required. The font files are in `TEX/resources/font/`.

> [!NOTE]
> The build command is not documented in the repository.
