# ДЗ13 · CI-агент і Self-Healing Policy

11 зафіксованих червоних білдів → triage/heal → адаптація B4. Гіпотези: **9/11**; real_defect→evaluator FHR: **0/11**; автономний FHR: **2/6**. Висновок: автономно лише Read/Compute, застосування правок — лише після рев’ю і daily-прогону.

[Матеріали для здачі](SUBMISSION.md) · [Основний звіт](evals/healer/heal_report.md) · [Політика](docs/self-healing-policy.md) · [Рядок 7 LRA](docs/launch-readiness-row-7.md).

[Червоний PR #1](https://github.com/roman-olshevskiy/paypilot-hw13/pull/1) закрито без merge. [PR #2](https://github.com/roman-olshevskiy/paypilot-hw13/pull/2): історичні **36/36 з D22**, отримані зі зміненим гейтом. [Обмеження і виправлення](evals/healer/heal_report.md#6-b4-результат-і-обмеження-перевірки). [Матеріали для здачі в LMS](SUBMISSION.md).

## Відтворення без API-витрат

З кореня репозиторію, Docker запущений:

```powershell
docker compose build eval
docker compose run --rm --entrypoint pytest eval tests -q
docker compose run --rm -e SET=l03 -e GATE=daily eval --dry-run
```

[Свіжий клон](reports/hw13/reproduction/README.md): 39 passed, 4 skipped; повторний підрахунок записаних результатів збігається байт у байт. Звичайний eval без --dry-run, triage, heal і review можуть витрачати API-кредит.

База — власний ДЗ12; агент і підрахунок — із L14. [Походження](docs/hw13/source-manifest.json) · [Generation Review Log](docs/hw13/generation-review-log.md).
