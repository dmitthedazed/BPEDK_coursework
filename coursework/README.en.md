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
| `TEX/surveys/` | final questionnaires: `survey_educators_final.tex` (all educator forms), `survey_parents_final.tex` (parent template) and `survey_parents_v30questions.tex` (all parent forms) |
| `TEX/generate_forms.gs` | Google Apps Script that creates 45 forms, 18 for educators and 27 for parents |
| `TEX/resources/` | preamble, fonts, logos, material covers, QR codes |

## Building

The documents use `fontspec` and the Times New Roman font, so XeLaTeX or LuaLaTeX is required. The font files are in `TEX/resources/font/`.

> [!NOTE]
> The build command is not documented in the repository.
