<div align="center">

# website

Статичний сайт курсової: опитування, сторінки матеріалів, QR-коди.

<p align="center"><b>Українська</b> · <a href="README.en.md">English</a></p>

</div>

[← До кореня репозиторію](../README.md)

## Структура

```text
index.html            головна
404.html
assets/               shared.css, shared.js, analytics.js, стилі сторінок, анімації
paper/                повний текст курсової
literature/           список літератури
reports/              звітність: масиви даних, аналітика
files/                coursework.pdf
survey/               survey.css, survey.js
  educators/          index.html, links.js
  parents/            index.html, links.js
m/                    хаб матеріалів і 15 сторінок
qr-codes/             SVG-коди для матеріалів, хабу й опитувань
data-entry/           локальний інструмент для внесення паперових анкет
robots.txt, sitemap.xml
```

## Опитування

`survey/educators/` і `survey/parents/` показують таймер і переводять на відповідну Google Form. Посилання на форми лежать у `links.js` поруч зі сторінкою.

## Локальний перегляд

```sh
python3 -m http.server -d website 8000
```

Сайт відкриється на `http://localhost:8000/`.

## Деплой

Публікується GitHub Actions з кореня репозиторію (папка `website/`).
