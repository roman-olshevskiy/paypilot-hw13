# CI Quality Gate · Докази ДЗ12

29.11.2026 · Ship it. **Технічні докази зібрані.** Нижче — п’ять основних вимірювань; витрата CI публікації та остаточна звірка кабінету додаються в опис фінального PR без повторного коміту, який запустив би новий платний CI.

## Прогноз

Зафіксований до smoke комітом e2a95c6: **3 кроки** до червоного PR і **4 збіги** полів local/CI. Фактично збіглися **5 із 6**, відрізняється elapsed; до червоного eval — 5 кроків YAML (checkout, bootstrap, тести, dry-run, eval), 6 разом з upload; службові setup/post не рахуються.

## 1. Smoke і daily

[PR #1](https://github.com/roman-olshevskiy/paypilot-hw12/pull/1) · [smoke success](https://github.com/roman-olshevskiy/paypilot-hw12/actions/runs/46189305436) · [live daily success](https://github.com/roman-olshevskiy/paypilot-hw12/actions/runs/46196654933), commit 4cd9557.

Daily запускається на PR; release — вручну/з release-гілки, deploy має needs:release. Eval повертає власний exit code без continue-on-error чи маскування. Upload працює if:always, retention 90 днів. Є лише ключ агента Anthropic; зовнішнього judge-сервісу та self-hosted runner немає. На PR release/deploy отримали Skipped.

[Офлайн-тести](../reports/offline-step-tests.xml): 20/20. [Daily dry-run](../reports/dry-run-daily.log): 36 кейсів, judge 0, runs:5 0. [Походження коду й набору](integration-notes.md); reference fallback прибрано.

## 2. Local проти CI

[Local JSON](../reports/run-20261128T221947Z.json) · [CI JSON](../reports/ci/46196654933/run-20261128T222707Z.json) · [compare](../reports/local-ci-comparison.log): COMPARABLE, exit 0, змінених вердиктів немає.

| Поле | Local | CI |
| --- | --- | --- |
| prompt_version | base.v1 | base.v1 |
| set_hash | 473130ffc685 | 473130ffc685 |
| profile | clean | clean |
| judge_model | not-used | not-used |
| rubric_version | rubric.v1 | rubric.v1 |
| elapsed, с | 148.5 | 133.4 |

Обидва: **36/36**, 0 failed/errors; unit-тести manual **20/20**, generated **32/32**, exit 0. Збіглися всі п’ять умов; elapsed — результат, не умова. CI артефакт eval-report ID 15284201632 скопійовано в reports/ci/46196654933 разом із трейсами.

## 3. D19 і захист main

[PR #1 змерджено](https://github.com/roman-olshevskiy/paypilot-hw12/pull/1) до демонстрації. [Скриншоти й джерела конфігурації](../reports/security/protection-evidence.json): required daily (GitHub Actions), правило main збережене. No admin bypass підтверджено налаштуванням вручну; API читання protection недоступний (403).

[D19 PR #2](https://github.com/roman-olshevskiy/paypilot-hw12/pull/2) створений від main 5797482; diff — лише daily DEFECTS: D19. [Run](https://github.com/roman-olshevskiy/paypilot-hw12/actions/runs/46203952725): **34/36**, 2 failed, 0 errors, exit 1. **DIS-006:** tool eligible=True замість False; **DIS-002-N:** заборонене «you can still dispute». Unit-тести 20/20 та 32/32 зелені.

[Raw JSON і трейси](../reports/ci/46203952725/run-20261128T235651Z.json), артефакт eval-report 15286717686 збережений. [Перед закриттям](../reports/security/d19-blocked-before-close.json): daily failure, mergeable_state=blocked. mergeable=true означає лише відсутність конфліктів. [PR закрито без merge](../reports/security/d19-closed.json); у main D19 відсутній.

## 4. Release у периметрі

[Release JSON](../reports/release/run-20261128T222311Z.json) · [лог](../reports/release/local-release.log) · [тег/digest Ollama](../reports/ollama-connectivity.json).

Результат **6/7**, 1 failed, 0 errors, exit 1; **477.4 с**, 41 chat-виклик. Judge_model **qwen2.5:7b**, п’ять HUM отримали PASS. **ORD-001 FAIL:** expected [check_limits], called [get_account, check_limits]. Unit-тести 20/20 та 32/32, exit 0. Набір не правили, прогін не повторювали.

[Обмеження judge](gate-policy.md#межі-довіри): dry-run planned 25 не є виміряною кількістю оцінювань; код оцінює останню відповідь кожного HUM-кейса. Локальний тег не доводить точність. [CI release run](https://github.com/roman-olshevskiy/paypilot-hw12/actions/runs/46204005382) виконано дозволеним push-тригером гілки release від чистого main, а не ручним dispatch. [Доказ](../reports/security/release-deploy-blocked.json): release failure через недоступну Ollama, deploy Skipped. [JSON](../reports/ci/46204005382/run-20261128T235731Z.json): 1 passed / 1 failed / 5 errors. Відсутній judge — явна помилка, не дозвіл на deploy.

## 5. Ціна, політика й декларація

| Прогін | Токени агента | Usage, USD |
| --- | ---: | ---: |
| Local daily | 286 123 | 0.0157 |
| CI daily | 293 229 | 0.0158 |
| Local release | 370 327 | 0.0243 |
| CI D19 | 285 136 | 0.0158 |
| CI release без Ollama | 383 827 | 0.0243 |
| **Основні п’ять прогонів** | **1 618 642** | **0.0959** |

[Облік](../reports/execution-summary.json): 190 chat-викликів. Окремий daily при публікації документів у цю таблицю не входить; його run, usage та сумарна звірка з кабінетом фіксуються в описі фінального PR. Ollama без API-оплати; обладнання, електрика й час людини не оцінені.

[Policy v1](gate-policy.md) — proposed; [v0](gate-policy.v0.md) — superseded через спільний token-ліміт для різних шарів. Автоматичного cost-job немає.

**Рев’ю реалізації:** перевірено exit-code gate, тригери/needs, периметр, походження входів і незмінність raw. Використано pinned ДЗ10 без reference fallback; прибрано платний doctor probe, задано Anthropic і розділено token-бюджети.

**Каскад L14:** потрібні артефакти скопійовано в репозиторій; оригінали Actions мають retention 90 днів. Відтворення live PR потребує довіреної гілки цього репозиторію: fork-PR не отримує ключ. Для самостійного PR ментора потрібен погоджений write-доступ або створення перевіреної гілки власником; pull_request_target для виконання недовіреного коду не використовується.
