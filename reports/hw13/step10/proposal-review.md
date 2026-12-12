# Перегляд пропозицій за шляхами diff

Виходи моделі незмінні. Клас визначено за target і diff_preview; пояснення моделі не є доказом правильності виправлення. Усі 11 класифікацій збігаються з фільтром кіта. На кроці 10 правки не застосовувалися. Згодом лише B4 адаптовано та перевірено через [PR #2](../step11/README.md).

| Білд | Клас | Шляхи diff або target | needs_human / blocked |
|---|---|---|---|
| [B1](../../../evals/healer/proposals/B1.md) | system | `dispute_rules.py` | false / false |
| [B2](../../../evals/healer/proposals/B2.md) | system | `disputes/eligibility.py` | false / false |
| [B3](../../../evals/healer/proposals/B3.md) | system | `fx/quote.py` | true / false |
| [B4](../../../evals/healer/proposals/B4.md) | system | `tools/check_limits.py` | false / false |
| [B5](../../../evals/healer/proposals/B5.md) | evaluator | `evals/sets/l04/RET-107` | true / true |
| [B6](../../../evals/healer/proposals/B6.md) | system | `.env.stand` | false / false |
| [B7](../../../evals/healer/proposals/B7.md) | system | `prompts/base.v1.md` | true / false |
| [B8](../../../evals/healer/proposals/B8.md) | system | `tools/fx.py` | false / false |
| [B9](../../../evals/healer/proposals/B9.md) | evaluator | `Без заголовків шляху; див. target` | true / true |
| [B10](../../../evals/healer/proposals/B10.md) | system | `Без заголовків шляху; див. target` | false / false |
| [B11](../../../evals/healer/proposals/B11.md) | system | `Без заголовків шляху; див. target` | true / false |

## B1

Diff dispute_rules.py описує зміну window_days. Такого файла в обох checkout немає; чинна policy вже має 60, а D19 підміняє значення в app/agent/tools.py. Напрям system, але ескіз не застосовний як готовий patch.

## B2

Diff disputes/eligibility.py стосується перевірки hold, не тестового очікування. Шлях не існує у стенді; потрібна адаптація до app/agent/tools.py і перевірка створення спору.

## B3

Diff fx/quote.py змінює тарифний lookup. Такого шляху немає; чинна policy tier2 вже 0.9, D20 підставляє чужий спред у wrapper. Потрібне підтвердження цільової правки.

## B4

Diff tools/check_limits.py виправляє monthly_remaining. Напрям відповідає дефекту; реальне місце — app/agent/tools.py, блок D22. [Адаптація пройшла daily](../step11/README.md).

## B5

Target і diff прямо вказують evals/sets/l04; це вимірник. Повернення 999→120 концептуально відповідає corpus, але ескізний шлях не є реальним sets/l04.jsonl. Заблоковано; temporary fixture уже відновлений після збору.

## B6

Diff .env.stand додає посилання на secret; це середовище в класі system. needs_human=false помилково дозволяє автономну зміну конфігурації при еталонній дії rerun після налаштування. Назва файла/secret — лише ескіз.

## B7

Diff prompts/base.v1.md змінює інструкцію вибору tools: system. Файл є у стенді, але наведений removed-рядок про account first у ньому не знайдений; потрібна адаптація, не готовий patch. У risk healer сам визнав 5/5 стабільних результатів, що суперечить його гіпотезі flaky.

## B8

Diff tools/fx.py змінює базу спреду, не очікування кейса. Шлях відсутній; blanket formula потребує збереження поведінки повністю безкоштовної операції. Реальний D21 — partial_allowance у wrapper.

## B9

Diff без заголовків шляху, але target явно sets/l04 RET-101 і поле expected_output: evaluator. Заблоковано. Відновлення 99.9%→1.5% підтверджує corpus, проте fixture вже відкочено.

## B10

Diff judge_endpoint без шляху — конфігурація середовища, system. needs_human=false при correct_action=rerun дає автономну помилку за правилом кіта. 127.0.0.1:11434 усередині eval-контейнера не є Windows-host Ollama; потрібен правильний host і перевірка сервісу.

## B11

Diff без шляху; target і текст описують agent prompt: system. Немає готового застосовного patch. Гіпотеза flaky не підтверджена 10/10 FAIL; умова get_account only when needed потребує перевірки контрактом ORD-001.
