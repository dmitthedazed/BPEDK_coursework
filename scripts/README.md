<div align="center">

# scripts

Обробка відповідей опитувань.

<p align="center"><b>Українська</b> · <a href="README.en.md">English</a></p>

</div>

[← До кореня репозиторію](../README.md)

## merge_data.py

Об'єднує онлайн-відповіді (Excel) і паперові анкети (CSV) у два CSV: для вихователів і для батьків.

Кодова книга береться з `generate_forms.gs`: форма вихователя N (1–18) і форма батьків N (1–27) відповідають парі матеріалів [T, V].

```sh
pip install openpyxl
python3 scripts/merge_data.py
```

> [!WARNING]
> Шляхи до вхідних файлів (`ONLINE_EDU`, `ONLINE_PAR`) жорстко прописані в `merge_data.py`. Змініть їх перед запуском.
