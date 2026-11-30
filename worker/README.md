# Комментарии к вопросам

Cloudflare Worker `civil-code-comments` и база D1 `civil-code-comments`. Принимает комментарии без регистрации (имя обязательно) со страницы «Вопросы юристам» и отдаёт их для показа.

- Чтение: `GET /comments?page=voprosy`
- Запись: `POST /comments` только с origin сайта; поле-ловушка от ботов, не больше 5 комментариев за 10 минут с одного адреса, текст до 4000 знаков. IP не хранится, только хеш с солью.
- Выкладка: `npx wrangler deploy` в этой папке.

Выгрузить все ответы для анализа:

    npx wrangler d1 execute civil-code-comments --remote --json --command "SELECT item, name, role, body, created FROM comments WHERE hidden = 0 ORDER BY item, created"

Скрыть комментарий (спам):

    npx wrangler d1 execute civil-code-comments --remote --command "UPDATE comments SET hidden = 1 WHERE id = <номер>"
