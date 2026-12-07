<div align="center">

# website

Сайт-архів курсової: результати, корпус матеріалів, текст роботи, дані.

<p align="center"><b>Українська</b> · <a href="README.en.md">English</a></p>

</div>

[← До кореня репозиторію](../README.md)

## Структура

```text
index.html            головна: дослідження, корпус, результати, висновки
404.html
assets/               site.css, site.js
fonts/                Allo, JetBrains Mono (woff2)
m/                    хаб корпусу, промпти і 15 сторінок матеріалів
paper/                зміст із переходом на сторінки PDF, цитування
data/                 CSV з відповідями вихователів і батьків
literature/           список джерел
files/                coursework.pdf
survey/, reports/     переадресації зі старих адрес
robots.txt, sitemap.xml, favicon.svg
```

HTML генерує [`../scripts/build_site.py`](../scripts/build_site.py); правте вміст там, а не в готових файлах. Мови: українська й англійська, перемикач на клієнті. Аналітики й cookies немає.

## Локальний перегляд

```sh
python3 scripts/build_site.py
python3 -m http.server -d website 8000
```

Сайт відкриється на `http://localhost:8000/`.

## Деплой

Живе на https://bpfk-kursova.occaecat.tech/. Після пушу в `main` GitHub Actions ([`deploy.yml`](../.github/workflows/deploy.yml)) заливає `website/` на сервер через rsync, а на старій адресі GitHub Pages лишає переадресації на новий домен.
