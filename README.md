# ДЗ13 · CI-агент і Self-Healing Policy

**Стан:** підготовлено до платних викликів; вимір ще не виконано.

- [Безкоштовні перевірки](reports/hw13/preflight/README.md) · [HTML](reports/hw13/preflight/report.html).
- [Прогноз до прогонів](docs/hw13/forecast.md): 5/6 правильних гіпотез, 1 false heal.
- [Походження коду](docs/hw13/source-manifest.json) · [План B2–B10](docs/hw13/collection-plan.json).
- [Generation Review Log](docs/hw13/generation-review-log.md).
- [Власний B1 із ДЗ12](evals/healer/red_builds/B1/run-20261128T235651Z.json).

База — власний гейт ДЗ12; агент і підрахунок імпортовано з L14. Історичні файли ДЗ12 не є результатами ДЗ13. Звіт healer’а, ≥10 людських міток, proposals і фінальна політика з’являться після вимірювання.

## Безкоштовна перевірка

У `.env` вказати STAND_DIR, L11_DIR і ключ за `.env.example`; ключі не комітяться.

```powershell
docker compose build eval
docker compose run --rm --entrypoint pytest eval tests -q
docker compose run --rm -e SET=l03 -e GATE=daily eval --dry-run
docker compose run --rm -e HW13_RUNTIME_PREFLIGHT=1 --entrypoint pytest eval tests/test_runtime_preflight.py -q
```

Звичайний `eval` без `--dry-run`, `triage`, `heal` і `review` можуть витрачати API-кредит. До них потрібні бюджет і дозвіл; перед healer’ом — окремий коміт людської розмітки. Перший push і CI ще не виконувалися.
