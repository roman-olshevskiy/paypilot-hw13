# ДЗ13 · Політика та B4: локальне рев’ю

**Статус: [draft PR #2](https://github.com/roman-olshevskiy/paypilot-hw13/pull/2), live daily зелений; merge ще не виконано.**

- [Self-Healing Policy v1](../../../docs/self-healing-policy.md), [навчальна v0 superseded](../../../docs/self-healing-policy.v0.md).
- [Адаптований diff B4](../../../patches/stand-fix-D22.patch), [джерело/хеші](../../../patches/stand-fix-D22.json), [початкова пропозиція](../../../evals/healer/proposals/B4.md).
- [Застосування лише в CI](../../../scripts/apply_stand_patch.py), [регресійні тести](../../../tests/test_b4_system_fix.py).

Правка замінює підстановку добового залишку в monthly_remaining_eur на розрахунок із місячного ліміту та витрат, зі збереженням нульової межі й округлення до центів. Реальне місце — app/agent/tools.py, а не ескіз tools/check_limits.py. Код engine-оракулів і набори не змінені. D22 залишається активним у daily. Це виправлення значення поля, не відключення дефектного профілю.

Локальний shared-стенд не змінювався. У CI після створення свіжих pinned-залежностей перевіряються HEAD/чистота/хеші; змінюється лише app/agent/tools.py. Скрипт відмовляється працювати поза GitHub Actions і при іншій версії. reports/stand-patch.json та .diff збережуть походження фактично зібраного CI-образу.

## Перевірки без оплати

| Перевірка | Результат | Артефакт |
|---|---|---|
| B4 на первинному тілі check_limits, D22 активний | 1 failed: 95086 != 964666 | [JUnit](before-fix.xml), [лог](before-fix.log) |
| Регресії з виправленим тілом, увесь offline-набір | 39 passed, 4 skipped | [JUnit](after-fix-ci-ready.xml), [лог](after-fix-ci-ready.log) |

Перевірено інші tier, межі місяця, перевищення місячного ліміту, валютну конвертацію та незмінність payload без D22. CI-випадок з уже виправленою mounted-залежністю також перевірено: baseline відновлюється лише в пам’яті тесту. Це function-level регресія, не доказ уже зеленого live API-гейта.

## Live daily та історія

[CI run 48981342382](https://github.com/roman-olshevskiy/paypilot-hw13/actions/runs/48981342382): **36/36, 0 failed, 0 errors**, profile **clean+D22**, 124.3 с. Manual 20/20, generated 32/32; offline CI 39 passed, 4 skipped. Triage/release/deploy skipped.

LIM-003: monthly_remaining_eur = **964666**, daily_remaining_eur = **95086**, as_of=2026-09-15. Manifest підтверджує зміну лише app/agent/tools.py від pinned 74f1995; D22 не вимкнено. Patch застосований детермінованим bootstrap після погодження публікації, не CI-моделлю.

[Before/after case comparison](b4-comparison.json) · [Live summary](live-summary.json) · [Patch manifest](../ci/48981342382/stand-patch.json) · [Фактичний diff](../ci/48981342382/stand-patch.diff) · [Native report](../ci/48981342382/run-20261212T134459Z.json) · [Job log](../ci/48981342382/daily-job.log).

Порівнюється той самий кейс/запит і бізнес-дата. Первинний B4 запускав лише LIM-003, а CI — усі 36 daily-кейсів, тому set_hash різний; порівнюваність цілих прогонів за шістьма полями не заявляється.

v0 збережено окремим комітом 6f1a532; v1, результати та B4 — 1ee1280. Freeze 2753932 передує першому коміту proposals. Новий PR залишається draft до фінального оформлення/рев’ю; merge — через merge commit без squash/rebase.

Витрата цього CI за native usage — **$0.0154**. Розрахунок ДЗ13 до кроку 11 — **≈$0.0813**, [звірено з кабінетом](../cost-reconciliation.md): $0.08 при точності $0.01. Фінальний комплект завершено локально; PR очікує рев’ю/публікації фінальних документів і merge.
