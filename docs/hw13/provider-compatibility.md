# Сумісність прямого Anthropic-клієнта

У першому D19 CI run 48975253495 daily завершився червоним, але triage отримав HTTP 400: `temperature is deprecated for this model`. Вердикту моделі не було; відповідь API й лог збережено, спробу не приховано.

Із прямого Anthropic payload вилучено temperature. Модель claude-haiku-5-5 та системні промпти не змінювалися; тепер використовується значення за замовчуванням API. Це виправлення несумісного параметра до першого успішного review/triage/heal, не повтор заради кращого вердикту. OpenRouter/OpenAI payload не змінено.

Offline перевірка payload та контексту: 8 passed. Заморожені 11 міток і їх SHA256 незмінні. Усі CI-прогони враховуються у витраті; HTTP 400 не має повернутого usage.

## Thinking і бюджет виходу

У другому CI 48975804329 API приймав запити, але `stop_reason=max_tokens`: за перші три відповіді всі 800 output-токенів пішли на thinking, четверта містила лише початок JSON. Кіт автоматично повторив порожні відповіді чотири рази. Усі чотири captures/usage збережено як ERROR, це не валідні вердикти.

Для прямого Anthropic явно задано `thinking: {type: disabled}` — підтримуваний режим Haiku 5.5. У первинному OpenRouter payload кіта reasoning уже вимкнений; для прямого Anthropic такого параметра бракувало. Max output лишився 800, системні промпти та labels не змінено. Усічення або порожній текст тепер одразу дають ERROR без повторних запитів; HTTP 429/5xx зберігають технічний retry.

Це окрема виправлена конфігурація CI, а не заміна помилкових результатів на успішні. До формального виміру 11 білдів обидві невдалі CI-спроби не входять; їхні витрати й обмеження зберігаються окремо.

Джерела, перевірено 12.12.2026: [Thinking troubleshooting](https://platform.claude.com/docs/en/build-with-claude/thinking-troubleshooting), [Thinking і max_tokens](https://platform.claude.com/docs/en/build-with-claude/thinking).
