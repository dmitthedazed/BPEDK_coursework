<div align="center">

# scripts

Обробка відповідей опитувань.

<p align="center"><b>Українська</b> · <a href="README.en.md">English</a></p>

</div>

[← До кореня репозиторію](../README.md)

## build_site.py

Генерує весь сайт у `website/`: головну, корпус, 15 сторінок матеріалів, текст роботи, дані, джерела, 404 і переадресації. Тексти казок і список літератури лежать у `scripts/site/`, цифри — у самому скрипті (усі з розд. III курсової).

```sh
python3 scripts/build_site.py
```

## merge_data.py

Об'єднує онлайн-відповіді (Excel) і паперові анкети (CSV) у два CSV: для вихователів і для батьків.

Кодова книга береться з `generate_forms.gs`: форма вихователя N (1–18) і форма батьків N (1–27) відповідають парі матеріалів [T, V].

```sh
pip install openpyxl
python3 scripts/merge_data.py
```

> [!NOTE]
> Скрипт шукає вхідні файли поруч із собою: `Вихователі.xlsx`, `Батьки.xlsx`, `responses_educators(2).csv`, `responses_parents(1).csv`. Сирих вхідних файлів у репозиторії немає. Зведені анонімізовані результати опубліковано в [`website/data/`](../website/data/).
