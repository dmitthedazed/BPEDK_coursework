<div align="center">

# Психологічна безпека та педагогічна доцільність ШІ-генерованого контенту для дошкільників

Курсова робота (BPEDK). Сайт з опитуваннями вихователів і батьків та корпусом із 15 матеріалів для сліпого оцінювання.

[![Deploy](https://github.com/dmitthedazed/BPEDK_coursework/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/dmitthedazed/BPEDK_coursework/actions/workflows/deploy-pages.yml)
![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-static-lightgrey?logo=github)

**[Відкрити сайт](http://dmitthedazed.github.io/BPEDK_coursework/)**

<p align="center"><b>Українська</b> · <a href="README.en.md">English</a></p>

</div>

## Що всередині

| Папка | Вміст |
|---|---|
| [`website/`](website/) | Статичний сайт: головна, опитування, сторінки матеріалів, QR-коди |
| [`coursework/`](coursework/) | LaTeX-джерела курсової, анкети, генератор Google Forms, методичні документи |
| [`scripts/`](scripts/) | Об'єднання онлайн-відповідей і паперових анкет у CSV |

Сайт і курсова розвиваються як окремі проєкти.

## Корпус матеріалів

15 одиниць двох типів. Коди використовуються для сліпого оцінювання.

### Відеофрагменти V1 – V6

Сторінка з таймером і автоматичним переходом на Google Drive.

| Код | Сторінка | Матеріал |
|:-:|---|---|
| V1 | [`m/grk/`](website/m/grk/index.html) | Ґруффало |
| V2 | [`m/pkd/`](website/m/pkd/index.html) | Кротик і Панда |
| V3 | [`m/ssn/`](website/m/ssn/index.html) | Шусть і Шуня |
| V4 | [`m/trk/`](website/m/trk/index.html) | Три пригоди Синього Трактора |
| V5 | [`m/tfi/`](website/m/tfi/index.html) | Тофі і Таємниця |
| V6 | [`m/prs/`](website/m/prs/index.html) | Пригоди поросятка |

### Текстові матеріали T1 – T9

Статичні сторінки казок з індивідуальними колірними темами.

| Код | Сторінка | Матеріал |
|:-:|---|---|
| T1 | [`m/spb/`](website/m/spb/index.html) | Навіщо кажуть "Спасибі" |
| T2 | [`m/dub/`](website/m/dub/index.html) | Дуб під вікном |
| T3 | [`m/ksh/`](website/m/ksh/index.html) | Покинуте кошеня |
| T4 | [`m/xhf/`](website/m/xhf/index.html) | Теплий хлібчик для друзів |
| T5 | [`m/bbp/`](website/m/bbp/index.html) | Бабусин пиріг |
| T6 | [`m/izh/`](website/m/izh/index.html) | Їжачкова яблучна знахідка |
| T7 | [`m/lsk/`](website/m/lsk/index.html) | Лисичка і чарівне зернятко |
| T8 | [`m/snc/`](website/m/snc/index.html) | Сонечко і хмаринка |
| T9 | [`m/pst/`](website/m/pst/index.html) | Пригоди Пстрика |

## Деплой

Пуш у `main` запускає GitHub Actions ([`deploy-pages.yml`](.github/workflows/deploy-pages.yml)), який публікує папку `website/` на GitHub Pages. Один раз потрібно ввімкнути `Settings → Pages → Source: GitHub Actions`.
