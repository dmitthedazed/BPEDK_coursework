<div align="center">

# website

Static site of the coursework: surveys, material pages, QR codes.

<p align="center"><a href="README.md">Українська</a> · <b>English</b></p>

</div>

[← Back to the repository root](../README.en.md)

## Layout

```text
index.html            home page
404.html
assets/               shared.css, shared.js, analytics.js, page styles, animations
paper/                full text of the coursework
literature/           reference list
reports/              reporting: data sets, analytics
files/                coursework.pdf
survey/               survey.css, survey.js
  educators/          index.html, links.js
  parents/            index.html, links.js
m/                    materials hub and 15 pages
qr-codes/             SVG codes for materials, the hub and the surveys
data-entry/           local tool for entering paper questionnaires
robots.txt, sitemap.xml
```

## Surveys

`survey/educators/` and `survey/parents/` show a timer and send the visitor to the matching Google Form. The form URLs are stored in `links.js` next to the page.

## Local preview

```sh
python3 -m http.server -d website 8000
```

The site opens at `http://localhost:8000/`.

## Deployment

Published by GitHub Actions from the repository root (the `website/` folder).
