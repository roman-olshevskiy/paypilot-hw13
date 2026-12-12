# Розмітка перед healer’ом

[11 записів JSONL](../../evals/healer/red_builds.jsonl) · [SHA256 і походження](label-freeze.json) · [Offline JUnit](../../reports/hw13/collection/label-freeze-tests.xml).

Мітки: 7 real_defect, 2 stale_case, 2 environment. Flaky не підтверджено. B7/B11 — дві серії одного сценарію, а не різні функціональні сценарії.

Людські формулювання з локальної таблиці збережено дослівно в `evidence.human_note`, включно з B7. Фактичні машинні докази — в `evidence.oracle_facts`. У контекст моделі передаються лише oracle_facts, звіти та трейси; label, correct_action, labeled_on і human_note не передаються. Це перевірено offline на всіх 11 записах: **28 passed, 4 skipped** (opt-in інтеграційні тести вимкнені).

Частину кейсів розібрано разом перед внесенням міток. Мітки зафіксовано до виходів власного healer’а; це не сліпа розмітка без навчального розбору. На момент freeze proposals/, triage_result.json і heal_result.json відсутні.

Наступні модельні запуски мають використовувати незмінний JSONL із коміту, що містить цей файл. Зміна розмітки після отримання відповідей потребує нового окремого виміру; історія не переписується.
