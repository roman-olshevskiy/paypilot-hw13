# Generation Review Log

Асистент переніс агент і підрахунок із L14, додав captures, інтеграцію CI, захист контексту та адаптацію B4. Модельні промпти й boundary-логіку виміру не підганяли під результат. Змінено Anthropic transport: temperature omitted, thinking disabled, невалідний вихід — ERROR; первинні спроби збережено.

| Частина | Критерій / перевірка | Результат |
|---|---|---|
| Контекст | Людські label/correct_action/notes не потрапляють у prompt | Offline-тести й перевірка 22 фактичних captures |
| Captures | Усі raw/usage/errors збережені, секрети не публікуються | Provider-тести; три CI спроби з помилками залишені в доказах |
| CI | Тільки red daily PR, contents:read; PR_BODY через env | [Live triage і job permissions](../../reports/hw13/ci/README.md); PR #1 закрито без merge |
| Звіт | Лише поточний artifact, відмова на старому/невалідному вході | Pointer-тести; CI comment із посиланням на artifact |
| Метрики | Чисельники, знаменники, Wilson; scope ≠ правильність patch | [Незалежна звірка](../../reports/hw13/step10/verified-metrics.json), [11 diff](../../reports/hw13/step10/proposal-review.md) |
| B4 | Реальна системна правка, D22 активний, оракули незмінні | До: 1 failed; після: 39 passed/4 skipped; live daily 36/36 |
| Відтворення | Свіжий клон без API-витрат | [Чотири перевірки exit 0](../../reports/hw13/reproduction/README.md) |

Людська робота: таблицю міток заповнено після перегляду доказів і спільного розбору частини кейсів; B7 збережено дослівно. Публікацію адаптації погоджено, остаточний merge/policy ще очікує підтвердження. Наведені програмні перевірки й розбір асистента не видаються за завершене людське рев’ю коду. Час людського рев’ю не виміряно.
