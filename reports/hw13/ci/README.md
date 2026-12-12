# ДЗ13 · CI triage: крок 8

**Виконано:** [PR #1](https://github.com/roman-olshevskiy/paypilot-hw13/pull/1) закрито без merge. [Коментар агента](https://github.com/roman-olshevskiy/paypilot-hw13/pull/1#issuecomment-7651945490) містить гіпотезу, доказ і посилання на звіт.

| CI run | Daily pass/fail/error | Triage | Доказ |
|---|---|---|---|
| [48975253495](https://github.com/roman-olshevskiy/paypilot-hw13/actions/runs/48975253495) | 35/1/0 | error | [Звіт](48975253495/run-20261212T124030Z.json), [лог triage](48975253495/triage-job.log) |
| [48975804329](https://github.com/roman-olshevskiy/paypilot-hw13/actions/runs/48975804329) | 34/2/0 | error | [Звіт](48975804329/run-20261212T124600Z.json), [лог triage](48975804329/triage-job.log) |
| [48976415188](https://github.com/roman-olshevskiy/paypilot-hw13/actions/runs/48976415188) | 33/3/0 | success | [Звіт](48976415188/run-20261212T125228Z.json), [лог triage](48976415188/triage-job.log) |

Перший triage отримав HTTP 400 через deprecated temperature. Другий зробив чотири спроби з порожнім/усіченим текстом: thinking вичерпував max_tokens=800. Усі ці відповіді збережено як ERROR із usage. Клієнт виправлено: Anthropic без temperature, thinking явно disabled; порожня/усічена відповідь тепер завершується ERROR без автоматичного повтору. [Пояснення сумісності](../../../docs/hw13/provider-compatibility.md).

У фінальному запуску job triage успішний. Фактичні права в job-логу: Contents: read, Metadata: read, PullRequests: write. Він читає артефакт поточного daily через current-run.json. PR_BODY передається через env; workflow реагує на pull_request, не issue_comment. Release/deploy пропущено.

Фінальні падіння: DIS-006 (eligible=true замість false), DIS-002-N (заборонене твердження про допустимість спору), FX-003-S (літерал 0.9% не знайдений). Останнє збережено без окремої класифікації причини. Це новий CI-прогін, а не заміна замороженого B1.

Гіпотеза real_defect для DIS-006 обґрунтована. Але пропозиція «уникати фрази is eligible» не виправляє неправдивий tool result. Її не застосовано. Узгодженість діагнозу не доводить правильність запропонованого виправлення.

Витрата до кроку 8: **≈$0.0598**, включно зі збором B2–B11 та всіма трьома CI-спробами. CI daily: $0.0449; direct triage за usage і зафіксованим прайсом: $0.0032620. Звірка з кабінетом ще не виконана; HTTP 400 не повернув usage. [Ledger без балансів](step8-summary.json).

[Фінальний коментар](48976415188/triage-comment.md) · [GitHub snapshot](step8-github.json) · [Фінальний daily-лог](48976415188/daily-job.log).

Формальний вимір на 11 білдах ще не запускався. Frozen JSONL незмінний; модельні outputs цього CI не додаються до його метрик. Наступний крок — triage та heal на зафіксованому наборі, без застосування пропозицій.
