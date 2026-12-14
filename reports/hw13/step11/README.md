# ДЗ13 · B4: історична перевірка PR #2

**Обмеження:** PR #2 одночасно змінив daily (DEFECTS=D22 і запуск через скрипт) та bootstrap. Результати нижче історичні: це не доказ проходження незмінного гейта. В активному daily відновлюються DEFECTS="", штатний eval і bootstrap без патча. Патч виноситься в окремий PR.

**[PR #2](https://github.com/roman-olshevskiy/paypilot-hw13/pull/2) змержено (47a4b8d); daily 36/36.**

- [Self-Healing Policy v1](../../../docs/self-healing-policy.md), [навчальна v0 superseded](../../../docs/self-healing-policy.v0.md).
- [Адаптований diff B4](https://github.com/roman-olshevskiy/paypilot-hw13/blob/1ee128031b2a44b894d9256fccf32d97c26a5aaa/patches/stand-fix-D22.patch), [джерело/хеші](../../../patches/stand-fix-D22.json), [початкова пропозиція](../../../evals/healer/proposals/B4.md).
- [Історичний helper застосування в CI](../../../scripts/apply_stand_patch.py), [регресійні тести](../../../tests/test_b4_system_fix.py).

Правка замінює підстановку добового залишку в monthly_remaining_eur на розрахунок із місячного ліміту та витрат, зі збереженням нульової межі й округлення до центів. Реальне місце — app/agent/tools.py, а не ескіз tools/check_limits.py. Код engine-оракулів і набори не змінені. У цьому історичному прогоні D22 був активним у daily. Це виправлення значення поля, не відключення дефектного профілю.

Локальний shared-стенд не змінювався. У CI після створення свіжих pinned-залежностей перевіряються HEAD/чистота/хеші; змінюється лише app/agent/tools.py. Скрипт відмовляється працювати поза GitHub Actions і при іншій версії. Походження CI-образу зафіксовано в reports/stand-patch.json та .diff.

## Перевірки без оплати

| Перевірка | Результат | Артефакт |
|---|---|---|
| B4 на первинному тілі check_limits, D22 активний | 1 failed: 95086 != 964666 | [JUnit](before-fix.xml), [лог](before-fix.log) |
| Регресії з виправленим тілом, увесь offline-набір | 39 passed, 4 skipped | [JUnit](after-fix-ci-ready.xml), [лог](after-fix-ci-ready.log) |

Перевірено інші tier, межі місяця, перевищення місячного ліміту, валютну конвертацію та незмінність payload без D22. CI-випадок з уже виправленою mounted-залежністю також перевірено: baseline відновлюється лише в пам’яті тесту. Це function-level регресія; live-доказ наведено нижче.

## Live daily та історія

[CI run 48981342382](https://github.com/roman-olshevskiy/paypilot-hw13/actions/runs/48981342382): **36/36, 0 failed, 0 errors**, profile **clean+D22**, 124.3 с. Manual 20/20, generated 32/32; offline CI 39 passed, 4 skipped. Triage/release/deploy skipped.

LIM-003: monthly_remaining_eur = **964666**, daily_remaining_eur = **95086**, as_of=2026-09-15. Manifest підтверджує зміну лише app/agent/tools.py від pinned 74f1995; D22 не вимкнено. Patch застосований детермінованим bootstrap після погодження публікації, не CI-моделлю.

[Before/after case comparison](b4-comparison.json) · [Live summary](live-summary.json) · [Patch manifest](../ci/48981342382/stand-patch.json) · [Фактичний diff](../ci/48981342382/stand-patch.diff) · [Native report](../ci/48981342382/run-20261212T134459Z.json) · [Job log](../ci/48981342382/daily-job.log).

До й після правки порівнюється LIM-003 з однаковими запитом і бізнес-датою. Первинний B4 запускав лише LIM-003, а CI — усі 36 daily-кейсів, тому set_hash різний; порівнюваність цілих прогонів за шістьма полями не заявляється.

v0 збережено окремим комітом 6f1a532; v1, результати та B4 — 1ee1280. Freeze 2753932 передує першому коміту proposals. PR #2 змержено без squash/rebase.

Витрата цього CI за native usage — **$0.0154**. Розрахунок ДЗ13 до кроку 11 — **≈$0.0813**, [звірено з кабінетом](../cost-reconciliation.md): $0.08 при точності $0.01. Наступний [publication CI](https://github.com/roman-olshevskiy/paypilot-hw13/actions/runs/48984137618) також дав 36/36, 0 errors, 118.1 с; usage $0.0153 враховано окремо від звірки кабінету.
