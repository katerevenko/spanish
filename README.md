# Курс испанского

Ежедневные уроки испанского (~45 минут) по учебникам И. А. Дышлевой:

1. «Курс испанского языка для начинающих», 2012.
2. «Gramática en uso. Испанский язык. Практическая грамматика», 2010.

Уроки — простые HTML-страницы, удобные для телефона: теория прямо на странице, задания с полями ввода, ответы и время на странице сохраняются в браузере, в конце кнопка «Скопировать ответы».

**Сайт:** https://katerevenko.github.io/spanish/

- `plan.md` — план курса (120 уроков).
- `lessons/NN/` — уроки.
- `answers/`, `notes/` — присланные ответы и их разбор.
- `topics/` — карта тем A1–C1 с прогрессом (https://katerevenko.github.io/spanish/topics/), данные в `topics/topics.json`.
- `AGENTS.md` — правила подготовки уроков и процесс.

## Учебники

PDF не хранятся в репозитории (`books/` в `.gitignore`). Их публичные ссылки в iCloud Drive:

- https://www.icloud.com/iclouddrive/0b0YsKrL6C1A8YYfANN4E4Aeg — «Курс испанского языка для начинающих»
- https://www.icloud.com/iclouddrive/0dd3qcIf4ozlq2tBguh2JIEpA — «Gramática en uso»

Скачать из консоли: POST с shortGUID из ссылки на CloudKit, в ответе `downloadURL` (в нём заменить `${f}` на имя файла):

```sh
curl -s -X POST 'https://ckdatabasews.icloud.com/database/1/com.apple.cloudkit/production/public/records/resolve' \
  -H 'Content-Type: text/plain' \
  --data '{"shortGUIDs":[{"value":"0b0YsKrL6C1A8YYfANN4E4Aeg"}]}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["results"][0]["rootRecord"]["fields"]["fileContent"]["value"]["downloadURL"].replace("${f}","book.pdf"))'
```

Ожидаемые файлы: `books/dyshlevaya-dlya-nachinayushchih-2012.pdf` (≈78 МБ), `books/dyshlevaya-gramatica-en-uso-2010.pdf` (≈31 МБ).
