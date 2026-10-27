<div align="center">

# coursework

LaTeX-джерела курсової роботи, анкети та супровідні документи.

<p align="center"><b>Українська</b> · <a href="README.en.md">English</a></p>

</div>

[← До кореня репозиторію](../README.md)

## Структура

| Шлях | Вміст |
|---|---|
| `TEX/thesis/coursework_main.tex` | основний текст курсової |
| `TEX/thesis/` | варіанти теоретичної частини: `coursework_theory_revised.tex`, `coursework_theory_short.tex`, `coursework_theory_humanized.tex`, `coursework_theory_revised_humanized.tex`, чернетка `coursework_draft_old.tex` |
| `TEX/surveys/` | анкети вихователів і батьків (кілька версій) |
| `TEX/generate_forms.gs` | Google Apps Script: створює 45 форм, 18 для вихователів і 27 для батьків |
| `TEX/resources/` | преамбула, шрифти, логотипи, обкладинки матеріалів, QR-коди |
| `TEX/theory_revision_plan.md` | план оновлення теоретичного розділу |
| `docs/` | методичні рекомендації та положення про курсові роботи (PDF) |

## Збирання

Документи використовують `fontspec` і шрифт Times New Roman, тому потрібен XeLaTeX або LuaLaTeX. Файли шрифту лежать у `TEX/resources/font/`.

> [!NOTE]
> Команда збирання в репозиторії не задокументована.
