# ДЗ13 · CI-агент і Self-Healing Policy

**Стан:** політика й B4-адаптація підготовлені локально, offline-регресія пройшла; live PR очікує рев’ю.

- [Політика v1](docs/self-healing-policy.md) · [B4: локальне рев’ю — крок 11](reports/hw13/step11/README.md).
- [Heal report](evals/healer/heal_report.md) · [Метрики й розбір — крок 10](reports/hw13/step10/README.md).
- [Triage та heal — крок 9](reports/hw13/step9/README.md) · [Перегляд пропозицій](reports/hw13/step9/review.html).
- [CI triage — крок 8](reports/hw13/ci/README.md).
- [Розмітка й контроль контексту](docs/hw13/label-freeze.md) · [JSONL](evals/healer/red_builds.jsonl).
- [Зібрані докази](reports/hw13/collection/README.md) · [Відповіді й tool results](reports/hw13/collection/review.html).
- [Безкоштовні перевірки](reports/hw13/preflight/README.md) · [HTML](reports/hw13/preflight/report.html).
- [Прогноз до прогонів](docs/hw13/forecast.md): 5/6 правильних гіпотез, 1 false heal.
- [Походження коду](docs/hw13/source-manifest.json) · [План B2–B10](docs/hw13/collection-plan.json).
- [Generation Review Log](docs/hw13/generation-review-log.md).
- [Власний B1 із ДЗ12](evals/healer/red_builds/B1/run-20261128T235651Z.json).

База — власний гейт ДЗ12; агент і підрахунок імпортовано з L14. Історичні файли ДЗ12 не є результатами ДЗ13. 11 людських міток зафіксовано, 11 пропозицій збережено; heal report містить вимір і аналіз; політика та зелений PR ще не готові. Flaky-вердикти на B7/B11 не відтворилися: 15/15 FAIL; це обмеження набору, не підстава приписати йому мітку flaky.

## Безкоштовна перевірка

У `.env` вказати STAND_DIR, L11_DIR і ключ за `.env.example`; ключі не комітяться.

```powershell
docker compose build eval
docker compose run --rm --entrypoint pytest eval tests -q
docker compose run --rm -e SET=l03 -e GATE=daily eval --dry-run
docker compose run --rm -e HW13_RUNTIME_PREFLIGHT=1 --entrypoint pytest eval tests/test_runtime_preflight.py -q
```

Звичайний `eval` без `--dry-run`, `triage`, `heal` і `review` можуть витрачати API-кредит. Платний збір дозволений і виконаний; перед healer’ом потрібен окремий коміт незалежної людської розмітки. Початковий push і CI виконано; PR #1 закрито без merge.
