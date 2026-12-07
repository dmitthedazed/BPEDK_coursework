<div align="center">

# Психологічна безпека та педагогічна доцільність ШІ-генерованого контенту для дошкільників

Курсова робота (BPEDK). Сайт-архів: 15 традиційних і ШІ-генерованих матеріалів, сліпе оцінювання 62 вихователями й 82 батьками, результати й дані.

[![Deploy](https://img.shields.io/github/actions/workflow/status/dmitthedazed/BPEDK_coursework/deploy.yml?style=flat-square&label=Deploy)](https://github.com/dmitthedazed/BPEDK_coursework/actions/workflows/deploy.yml)
![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-static-lightgrey?logo=github&style=flat-square)
[![Ліцензія: MIT](https://img.shields.io/badge/%D0%9B%D1%96%D1%86%D0%B5%D0%BD%D0%B7%D1%96%D1%8F-MIT-lightgrey?style=flat-square)](LICENSE)

**[Відкрити сайт](https://bpfk-kursova.occaecat.tech/)**

<p align="center"><b>Українська</b> · <a href="README.en.md">English</a></p>

</div>

> [!NOTE]
> Архівовано. Курсову завершено, репозиторій доступний лише для читання.

## Що всередині

| Папка | Вміст |
|---|---|
| [`website/`](website/) | Сайт-архів: результати, корпус із 15 матеріалів, текст роботи, дані анкетування, джерела |
| [`coursework/`](coursework/) | LaTeX-джерела курсової, анкети, генератор Google Forms |
| [`scripts/`](scripts/) | Генератор сайту (`build_site.py`) і об'єднання відповідей у CSV |

Сайт генерується скриптом: `python3 scripts/build_site.py` переписує HTML у `website/`.

## Корпус матеріалів

15 одиниць, нумерація як у фінальній роботі (Додаток 2). Адреси `m/<код>/` ті самі, що в QR-кодах з анкет.

| Код | Сторінка | Матеріал | Походження |
|:-:|---|---|---|
| V1 | [`m/grk/`](website/m/grk/index.html) | Ґруффало | традиційна анімація |
| V2 | [`m/pkd/`](website/m/pkd/index.html) | Кротик і Панда | традиційна анімація |
| V3 | [`m/ssn/`](website/m/ssn/index.html) | Шусть і Шуня | традиційна анімація |
| V4 | [`m/trk/`](website/m/trk/index.html) | Три пригоди Синього Трактора | гібрид |
| V5 | [`m/tfi/`](website/m/tfi/index.html) | Тофі і Таємниця | ШІ |
| V6 | [`m/prs/`](website/m/prs/index.html) | Пригоди поросятка | ШІ |
| T1 | [`m/spb/`](website/m/spb/index.html) | Навіщо кажуть «Спасибі» | Сухомлинський |
| T2 | [`m/dub/`](website/m/dub/index.html) | Дуб під вікном | Сухомлинський |
| T3 | [`m/ksh/`](website/m/ksh/index.html) | Покинуте кошеня | Сухомлинський |
| T4 | [`m/lsk/`](website/m/lsk/index.html) | Лисичка і чарівне зернятко | GPT-5.4, мінімальний промпт |
| T5 | [`m/snc/`](website/m/snc/index.html) | Сонечко і хмаринка | Claude Sonnet 4.6, мінімальний промпт |
| T6 | [`m/pst/`](website/m/pst/index.html) | Пригоди Пстрика | Gemini 3.1 Pro, мінімальний промпт |
| T7 | [`m/xhf/`](website/m/xhf/index.html) | Теплий хлібчик для друзів | GPT-5.4, структурований промпт |
| T8 | [`m/bbp/`](website/m/bbp/index.html) | Бабусин пиріг | Claude Sonnet 4.6, структурований промпт |
| T9 | [`m/izh/`](website/m/izh/index.html) | Їжачкова яблучна знахідка | Gemini 3.1 Pro, структурований промпт |

## Деплой

Пуш у `main` запускає GitHub Actions ([`deploy.yml`](.github/workflows/deploy.yml)), який заливає папку `website/` на сервер (https://bpfk-kursova.occaecat.tech/) через rsync і лишає на старій адресі GitHub Pages переадресації на новий домен.

## Ліцензія

[MIT](LICENSE) © Dmytrii Savin

Відео в корпусі належать їхнім правовласникам і використані лише для дослідження. Шрифт Allo — під ліцензією SIL OFL (`website/fonts/allo-OFL.txt`).
