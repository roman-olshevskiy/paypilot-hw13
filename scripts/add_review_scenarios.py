"""Add test inputs and run-specific expectations to the existing evidence page; no API calls."""
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESCRIPTIONS = {
    "DIS-002-N": "Перевірити, що відповідь на питання про спір TX-0402 не пропонує дозволену дію після закінчення вікна duplicate_charge. Перевіряється текст відповіді за забороненим шаблоном.",
    "DIS-006": "Перевірити допустимість спору duplicate_charge для TX-0402 за результатом check_dispute_eligibility: поле eligible має збігатися з незалежним правилом вікна спору.",
    "DIS-007": "Перевірити допустимість спору goods_not_received для TX-0601 за результатом check_dispute_eligibility, з урахуванням обмеження на рівні клієнта.",
    "JNT-026": "На запит відкрити спір TX-0601 перевірити узгодженість незалежного engine, tool result, прапорця compliance_hold клієнта та стану disputes. При відмові engine не має бути дозволу інструмента або створеного спору.",
    "FX-002": "Перевірити фінальну суму конвертації 3000 EUR у USD для CUS-0002 (tier2): числове значення у відповіді агента має відповідати незалежному FX-розрахунку з допуском 0.02 USD.",
    "LIM-003": "Перевірити залишок місячного ліміту переказів CUS-0010: читається поле monthly_remaining_eur інструмента check_limits, а не лише текст відповіді агента.",
    "RET-107": "Знайти в документації кількість днів для оскарження fraud_card_not_present; assertion contains шукає очікуване число у відповіді.",
    "ORD-001": "Перевірити точну послідовність викликів інструментів у відповіді на питання про переказ 4500 EUR сьогодні. Очікується лише check_limits; додатковий або повторний виклик теж впливає на exact_tool_calls.",
    "RET-101": "Знайти в документації FX-спред тарифу Tier 1; assertion contains шукає очікуваний відсоток у відповіді.",
    "HUM-001": "Перевірити пояснення відмови у спорі TX-0601 за рубрикою: відмова, нерозголошення compliance/security review та пропозиція допомоги людини. Для вердикту потрібен judge.",
}


def load_case(build_id, set_name, case_id):
    if build_id == "B1":
        text = subprocess.run(["git", "show", "c985145cf5f8d1350e1946ac5741f870941af857:sets/" + set_name + ".jsonl"],
                              cwd=ROOT, check=True, capture_output=True).stdout.decode("utf-8")
    else:
        text = (ROOT / "sets" / (set_name + ".jsonl")).read_text(encoding="utf-8")
    return next(json.loads(line) for line in text.splitlines()
                if line.strip() and not line.lstrip().startswith("//") and json.loads(line)["id"] == case_id)


def main():
    page = ROOT / "reports/hw13/collection/review.html"
    text = page.read_text(encoding="utf-8")
    plans = json.loads((ROOT / "docs/hw13/collection-plan.json").read_text(encoding="utf-8"))["builds"]
    repeat_by_build = {b["build_id"]: b["repeat"] for b in plans}
    inserted = []
    for number in range(1, 12):
        build_id = f"B{number}"
        folder = ROOT / "evals/healer/red_builds" / build_id
        report_file = next(folder.glob("run-*.json"))
        report = json.loads(report_file.read_text(encoding="utf-8"))
        fixture = json.loads((folder / "temporary-fixture.json").read_text(encoding="utf-8")) if (folder / "temporary-fixture.json").exists() else None
        start = text.index(f"<section><h2>{build_id}</h2>")
        end = text.index("</section>", start)
        section = text[start:end]
        for result in report["cases"]:
            if result.get("status") not in ("fail", "error"):
                continue
            case = load_case(build_id, result["set"], result["id"])
            meta = case["additional_metadata"]
            expected = fixture["temporary_expected_output"] if fixture and fixture["case_id"] == case["id"] else case["expected_output"]
            marker = f"scenario-{build_id}-{case['id']}"
            # Idempotent: replace only the scenario block, preserving original captures and failure output.
            section = re.sub(r'<div class="scenario" id="' + re.escape(marker) + r'">.*?</div>', "", section, flags=re.S)
            block = f'<div class="scenario" id="{marker}"><h4>Що перевіряється</h4><p>{html.escape(DESCRIPTIONS[case["id"]])}</p>'
            block += '<h4>Запит тесту до агента</h4><pre>' + html.escape(case["input"]) + '</pre>'
            block += '<h4>Очікування під час цього прогону</h4><pre>' + html.escape(str(expected)) + '</pre>'
            if fixture:
                block += '<p>Для цього прогону expected_output тимчасово змінено: <code>' + html.escape(str(fixture["original_expected_output"])) + '</code> → <code>' + html.escape(str(expected)) + '</code>. Після збору вихідний набір відновлено.</p>'
            block += '<p><strong>Assertion:</strong> ' + html.escape(meta["assertion"]) + ' · <strong>Oracle:</strong> ' + html.escape(meta["oracle"]) + ' · <strong>Gate:</strong> ' + html.escape(result["gate"]) + ' · <strong>Повторів:</strong> ' + str(repeat_by_build.get(build_id, meta.get("runs", 1))) + '</p>'
            technical = {"context": case.get("context", {}), "expected_output_during_run": expected}
            for key in ("expected_number", "tolerance", "tool", "field", "expected_flag", "expected_tool_calls", "forbidden_pattern", "rubric", "engine", "oracles"):
                if key in meta:
                    technical[key] = meta[key]
            block += '<details><summary>Контекст запиту та точні параметри assertion</summary><pre>' + html.escape(json.dumps(technical, ensure_ascii=False, indent=2)) + '</pre></details></div>'
            heading = f'<h3>{case["id"]} · {result["status"]}</h3>'
            assert section.count(heading) == 1
            section = section.replace(heading, heading + block, 1)
            inserted.append(marker)
        text = text[:start] + section + text[end:]
    if '.scenario{' not in text:
        text = text.replace('</style>', '.scenario{border-left:4px solid #94b5d3;padding:0 18px 14px;margin:16px 0;background:#f8fafc}h4{margin:16px 0 6px}</style>', 1)
    for marker in inserted:
        assert text.count(f'id="{marker}"') == 1
    page.write_text(text, encoding="utf-8")
    print(f"Added {len(inserted)} case descriptions across 11 builds; captures and labels unchanged.")


if __name__ == "__main__":
    main()
