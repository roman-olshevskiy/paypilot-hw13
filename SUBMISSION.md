# Матеріали для здачі в LMS · ДЗ13

**Рішення:** дозволити агенту Read/Compute; Write — лише після рев’ю, daily-прогону та merge PR. [Основний звіт](evals/healer/heal_report.md).

| Критерій | Артефакт / доказ |
|---|---|
| CI-агент і межі доступу | [triage.py](evals/agent/triage.py), [CI та коментар](reports/hw13/ci/README.md), [Generation Review Log](docs/hw13/generation-review-log.md) |
| ≥10 розмічених червоних білдів до healer’а | [11 записів JSONL](evals/healer/red_builds.jsonl), [freeze 2753932 і походження](docs/hw13/label-freeze.md), [сценарії й відповіді](reports/hw13/collection/review.html) |
| Дві частоти, інтервали, матриця, класи й промах | [Heal report](evals/healer/heal_report.md), [score](evals/healer/score.json), [незалежна звірка](reports/hw13/step10/verified-metrics.json) |
| Пропозиції не змінюють evaluator; системна правка проходить гейт | [11 proposals](evals/healer/proposals), [розбір diff](reports/hw13/step10/proposal-review.md), [B4 до/після та manifest](reports/hw13/step11/README.md) |
| Десять рядків Self-Healing Policy, мандат Ship it | [v1](docs/self-healing-policy.md), [v0 superseded](docs/self-healing-policy.v0.md) |
| Декларація AI: виходи агента / контроль / критерії рев’ю | [Розділ 7 звіту](evals/healer/heal_report.md#7-декларація-ai-і-готовність-до-каскаду) |
| Рядок 7 Launch Readiness | [Витяг рядків 3–7 policy](docs/launch-readiness-row-7.md) |

[PR #1](https://github.com/roman-olshevskiy/paypilot-hw13/pull/1) — червоний, закритий без merge; [коментар агента](https://github.com/roman-olshevskiy/paypilot-hw13/pull/1#issuecomment-7651945490). [PR #2](https://github.com/roman-olshevskiy/paypilot-hw13/pull/2) — адаптація B4, **36/36 зі зміненим daily**, містить п’ять полів запису. Це не доказ проходження незмінного гейта; [обмеження перевірки](evals/healer/heal_report.md#6-b4-результат-і-обмеження-перевірки). Змержено через **merge commit 47a4b8d**, без squash/rebase.

[Витрати: $0.08 за кабінетом](reports/hw13/cost-reconciliation.md) · [Відтворення зі свіжого клону](reports/hw13/reproduction/README.md) · [Команди](README.md#відтворення-без-api-витрат).
