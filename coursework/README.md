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
| `TEX/surveys/` | фінальні анкети: `survey_educators_final.tex` (усі анкети вихователів), `survey_parents_final.tex` (шаблон для батьків) і `survey_parents_v30questions.tex` (усі анкети батьків) |
| `TEX/generate_forms.gs` | Google Apps Script: створює 45 форм, 18 для вихователів і 27 для батьків |
| `TEX/resources/` | преамбула, шрифти, логотипи, обкладинки матеріалів, QR-коди |

## Збирання

Документи використовують `fontspec` і шрифт Times New Roman, тому потрібен XeLaTeX або LuaLaTeX. Файли шрифту лежать у `TEX/resources/font/`.

> [!NOTE]
> Команда збирання в репозиторії не задокументована.
