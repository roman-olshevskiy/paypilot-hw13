# ДЗ13 · безкоштовна підготовка

12.12.2026 · Історичний зріз перед платними викликами. [Підсумковий звіт](../../../evals/healer/heal_report.md).

| Перевірка | Результат |
|---|---|
| Offline-тести контуру й інструментів | 27 passed, 1 skipped — runtime-тест увімкнено окремо |
| Власні тести ДЗ10 | 52 passed; 1 warning про cache на read-only mount |
| GET-only preflight стенду | 1 passed; без /chat і зміни profile |
| Daily dry-run | 36 кейсів, 36 запланованих agent-викликів, 0 judge; фактичних викликів немає |
| Dry-run B2–B10 | Усі 9 команд exit 0 |
| Провайдер і модель контейнера | anthropic / claude-haiku-5-5; ключ відповідає локальному HW13 .env |
| Git | .env ігнорується; sets/, specs/, ADR незмінні |

Прогноз до прогонів: **5/6** правильних гіпотез, **1 false heal**. Записано у [forecast.md](../../../docs/hw13/forecast.md), стан до підготовчого коміту. B1 скопійовано з власного ДЗ12 разом із 36 трейсами без зміни байтів.

Перший запуск нових тестів виявив помилку шляхів імпорту. Додано conftest.py; повторено лише невдалі перевірки. Початкові результати збережено у [summary.json](summary.json), фінальні — [readiness.json](readiness.json). JUnit: [offline](offline-tests-fixed.xml), [ДЗ10](l11-tests.xml), [runtime](runtime-fixed.xml).

Цей етап не містив платних викликів. Подальші [CI](../ci/README.md) та [вимір healer’а](../step9/README.md) збережені окремо.
