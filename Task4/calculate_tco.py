from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

ASSUMPTIONS = [
    ("case", "ALERTS_PER_MONTH", 35_000, "operations", "Из кейса", "Да"),
    ("case", "REVIEWS_PER_MONTH", 10_000, "reviews", "Из кейса", "Да"),
    ("case", "REVIEW_MINUTES_BASELINE", 12, "minutes", "Из кейса", "Да"),
    ("case", "STAFF_COUNT", 25, "FTE", "Из кейса", "Да"),
    ("case", "ANNUAL_PAYROLL_RUB", 45_000_000, "RUB/year", "Из кейса", "Да"),
    ("case", "PILOT_LABELED_OPERATIONS", 6_000, "operations", "План пилота", "Да"),
    ("case", "PILOT_RANDOM_OPERATIONS", 3_000, "operations", "План пилота", "Да"),
    ("assumption", "PRODUCTIVE_HOURS_PER_FTE_MONTH", 140, "hours", "Оценка; утверждает HR/владелец процесса", "Да"),
    ("assumption", "DOUBLE_REVIEW_SHARE", 0.20, "share", "Предлагаемый дизайн разметки", "Да"),
    ("assumption", "ADJUDICATION_SHARE_OF_DOUBLE", 0.15, "share", "Оценка до пилота", "Нет"),
    ("assumption", "EXPERT_REVIEW_RATE_RUB_HOUR", 1_500, "RUB/hour", "Внутренняя сметная оценка", "Да"),
    ("assumption", "DELIVERY_RATE_RUB_HOUR", 2_500, "RUB/hour", "Внутренняя смешанная ставка", "Да"),
    ("assumption", "DS_RATE_RUB_HOUR", 3_000, "RUB/hour", "Внутренняя сметная оценка", "Да"),
    ("assumption", "PILOT_DATA_HOURS", 320, "hours", "Смета работ", "Да"),
    ("assumption", "PILOT_INTEGRATION_HOURS", 300, "hours", "Смета работ", "Да"),
    ("assumption", "PILOT_MODEL_HOURS", 240, "hours", "Смета работ", "Да"),
    ("assumption", "PILOT_SECURITY_QA_HOURS", 160, "hours", "Смета работ", "Нет"),
    ("assumption", "PILOT_INFRASTRUCTURE_RUB", 90_000, "RUB", "Резерв on-prem на пилот", "Нет"),
    ("assumption", "HARDENING_HOURS", 840, "hours", "Смета: reliability, registry, monitoring, QA, training, exit docs", "Да"),
    ("assumption", "HARDENING_ENVIRONMENT_RUB", 100_000, "RUB", "Резерв среды", "Нет"),
    ("assumption", "RUN_INFRASTRUCTURE_RUB_YEAR", 600_000, "RUB/year", "Оценка on-prem; рыночный benchmark в sources.md", "Да"),
    ("assumption", "RUN_DATA_MLOPS_RUB_YEAR", 600_000, "RUB/year", "0,25 FTE × 12 × 200 000 ₽/мес", "Да"),
    ("assumption", "RUN_SUPPORT_RUB_YEAR", 432_000, "RUB/year", "0,2 FTE × 12 × 180 000 ₽/мес", "Да"),
    ("assumption", "RUN_REGRESSION_SECURITY_RUB_YEAR", 600_000, "RUB/year", "4 прогона × 60 ч × 2 500 ₽/ч", "Да"),
    ("assumption", "RUN_EXIT_TEST_RUB_YEAR", 150_000, "RUB/year", "Ежегодная проверка переносимости", "Нет"),
    ("assumption", "RUN_MONTHS_IN_24M_PLAN", 18, "months", "3 мес. пилот + 3 мес. hardening", "Да"),
    ("market", "YC_VCPU_100_RUB_HOUR", 1.24, "RUB/vCPU-hour", "Yandex Cloud, 07.12.2026", "Нет"),
    ("market", "YC_RAM_RUB_GB_HOUR", 0.33, "RUB/GB-hour", "Yandex Cloud, 07.12.2026", "Нет"),
    ("market", "YC_OBJECT_STANDARD_RUB_GB_MONTH", 2.376, "RUB/GB-month", "Yandex Cloud, 07.12.2026", "Нет"),
    ("market", "YC_SNAPSHOT_RUB_GB_HOUR", 0.0051, "RUB/GB-hour", "Yandex Cloud, 07.12.2026", "Нет"),
    ("market", "SELECTEL_T4_RUB_HOUR", 58.83, "RUB/hour", "Selectel, 07.12.2026; не входит в base", "Нет"),
]
VALUES = {row[1]: row[2] for row in ASSUMPTIONS}


def money(value: float) -> float:
    return round(value, 2)


loaded_hour = VALUES["ANNUAL_PAYROLL_RUB"] / (
    VALUES["STAFF_COUNT"] * 12 * VALUES["PRODUCTIVE_HOURS_PER_FTE_MONTH"]
)

pilot_double_hours = (
    VALUES["PILOT_LABELED_OPERATIONS"]
    * VALUES["DOUBLE_REVIEW_SHARE"]
    * VALUES["REVIEW_MINUTES_BASELINE"]
    / 60
)
pilot_adjudication_hours = pilot_double_hours * VALUES["ADJUDICATION_SHARE_OF_DOUBLE"]
pilot_label_cost = (
    (pilot_double_hours + pilot_adjudication_hours)
    * VALUES["EXPERT_REVIEW_RATE_RUB_HOUR"]
)
pilot_delivery_cost = (
    (VALUES["PILOT_DATA_HOURS"] + VALUES["PILOT_INTEGRATION_HOURS"] + VALUES["PILOT_SECURITY_QA_HOURS"])
    * VALUES["DELIVERY_RATE_RUB_HOUR"]
    + VALUES["PILOT_MODEL_HOURS"] * VALUES["DS_RATE_RUB_HOUR"]
)
pilot_total = pilot_delivery_cost + pilot_label_cost + VALUES["PILOT_INFRASTRUCTURE_RUB"]
hardening_total = (
    VALUES["HARDENING_HOURS"] * VALUES["DELIVERY_RATE_RUB_HOUR"]
    + VALUES["HARDENING_ENVIRONMENT_RUB"]
)

run_double_hours_year = (
    1_000
    * VALUES["DOUBLE_REVIEW_SHARE"]
    * VALUES["REVIEW_MINUTES_BASELINE"]
    / 60
    * 12
)
run_adjudication_hours_year = run_double_hours_year * VALUES["ADJUDICATION_SHARE_OF_DOUBLE"]
run_label_cost = (
    (run_double_hours_year + run_adjudication_hours_year)
    * VALUES["EXPERT_REVIEW_RATE_RUB_HOUR"]
)
run_annual = sum([
    VALUES["RUN_INFRASTRUCTURE_RUB_YEAR"],
    VALUES["RUN_DATA_MLOPS_RUB_YEAR"],
    VALUES["RUN_SUPPORT_RUB_YEAR"],
    run_label_cost,
    VALUES["RUN_REGRESSION_SECURITY_RUB_YEAR"],
    VALUES["RUN_EXIT_TEST_RUB_YEAR"],
])
run_total = run_annual * VALUES["RUN_MONTHS_IN_24M_PLAN"] / 12
tco_24m = pilot_total + hardening_total + run_total

benefit_per_minute_year = (
    VALUES["REVIEWS_PER_MONTH"]
    / 60
    * 12
    * loaded_hour
)
benefit_per_minute_18m = benefit_per_minute_year * VALUES["RUN_MONTHS_IN_24M_PLAN"] / 12
breakeven_minutes = tco_24m / benefit_per_minute_18m

scenario_rows = []
for reduction in (0.15, 0.25, 3.2 / 12, 0.35):
    minutes = 12 * reduction
    annual_value = benefit_per_minute_year * minutes
    value_18m = benefit_per_minute_18m * minutes
    scenario_rows.append({
        "time_reduction_pct": round(reduction * 100, 2),
        "minutes_saved_per_review": round(minutes, 4),
        "annual_capacity_value_rub": money(annual_value),
        "18m_capacity_value_rub": money(value_18m),
        "24m_tco_rub": money(tco_24m),
        "24m_net_capacity_effect_rub": money(value_18m - tco_24m),
    })

# Вилка ставки высвобождаемой ёмкости: база 140 ч/мес консервативна;
# 80 ч/мес следует из кейса (10 000 разборов x 12 мин = 2 000 ч на 25 человек).
rate_rows = []
for hours in (140, 110, 80):
    rate = VALUES["ANNUAL_PAYROLL_RUB"] / (VALUES["STAFF_COUNT"] * 12 * hours)
    per_minute_year = VALUES["REVIEWS_PER_MONTH"] / 60 * 12 * rate
    per_minute_18m = per_minute_year * VALUES["RUN_MONTHS_IN_24M_PLAN"] / 12
    rate_rows.append({
        "productive_hours_per_fte_month": hours,
        "loaded_hour_rub": money(rate),
        "value_per_minute_saved_rub_year": money(per_minute_year),
        "breakeven_minutes_saved_per_review": round(tco_24m / per_minute_18m, 2),
    })

# Обратная оценка: сколько должна стоить одна предотвращённая жалоба,
# чтобы сценарий 25% (3 мин) окупил полный TCO. Стоимость жалобы в кейсе не дана.
gap_25 = tco_24m - benefit_per_minute_18m * 12 * 0.25
gap_25 = max(gap_25, 0.0)
months = VALUES["RUN_MONTHS_IN_24M_PLAN"]
complaint_breakeven = {
    str(k): money(gap_25 / months / k) for k in (5, 10, 20)
}

compute_year = 2 * 720 * 12 * (
    8 * VALUES["YC_VCPU_100_RUB_HOUR"] + 32 * VALUES["YC_RAM_RUB_GB_HOUR"]
)
object_year = 500 * VALUES["YC_OBJECT_STANDARD_RUB_GB_MONTH"] * 12
snapshot_year = 200 * VALUES["YC_SNAPSHOT_RUB_GB_HOUR"] * 720 * 12
cloud_reference = compute_year + object_year + snapshot_year
gpu_reference = VALUES["SELECTEL_T4_RUB_HOUR"] * 720 * 12

summary = {
    "loaded_payroll_hour_rub": money(loaded_hour),
    "pilot_label_hours": money(pilot_double_hours + pilot_adjudication_hours),
    "pilot_label_cost_rub": money(pilot_label_cost),
    "pilot_delivery_cost_rub": money(pilot_delivery_cost),
    "pilot_total_rub": money(pilot_total),
    "hardening_total_rub": money(hardening_total),
    "run_label_hours_year": money(run_double_hours_year + run_adjudication_hours_year),
    "run_label_cost_rub_year": money(run_label_cost),
    "run_annual_rub": money(run_annual),
    "run_18m_rub": money(run_total),
    "tco_24m_rub": money(tco_24m),
    "run_cost_per_flagged_operation_rub": money(run_annual / (VALUES["ALERTS_PER_MONTH"] * 12)),
    "run_cost_per_reviewed_operation_rub": money(run_annual / (VALUES["REVIEWS_PER_MONTH"] * 12)),
    "tco_24m_per_flagged_operation_rub": money(tco_24m / (VALUES["ALERTS_PER_MONTH"] * 24)),
    "annual_value_per_minute_saved_rub": money(benefit_per_minute_year),
    "breakeven_minutes_saved_per_review_24m": round(breakeven_minutes, 4),
    "cloud_reference_compute_rub_year": money(compute_year),
    "cloud_reference_object_rub_year": money(object_year),
    "cloud_reference_snapshots_rub_year": money(snapshot_year),
    "cloud_reference_total_rub_year": money(cloud_reference),
    "gpu_t4_reference_rub_year": money(gpu_reference),
    "gap_25pct_scenario_rub": money(gap_25),
    "required_value_per_avoided_complaint_rub": complaint_breakeven,
}

with (ROOT / "tco-assumptions.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["category", "id", "value", "unit", "basis", "critical_for_decision"])
    writer.writerows(ASSUMPTIONS)

with (ROOT / "tco-scenarios.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(scenario_rows[0]))
    writer.writeheader()
    writer.writerows(scenario_rows)

with (ROOT / "tco-breakdown.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["stage", "item", "amount_rub", "basis"])
    writer.writerow(["pilot", "Data, integration, model, security/QA", money(pilot_delivery_cost), "hours × internal rates"])
    writer.writerow(["pilot", "Second review and adjudication", money(pilot_label_cost), f"{summary['pilot_label_hours']} h × 1500 RUB/h"])
    writer.writerow(["pilot", "Infrastructure", VALUES["PILOT_INFRASTRUCTURE_RUB"], "internal reserve"])
    writer.writerow(["hardening", "Production hardening", money(hardening_total), "840 h + environment"])
    writer.writerow(["run", "Infrastructure / year", VALUES["RUN_INFRASTRUCTURE_RUB_YEAR"], "internal reserve; market benchmark separate"])
    writer.writerow(["run", "Data/MLOps / year", VALUES["RUN_DATA_MLOPS_RUB_YEAR"], "0.25 FTE"])
    writer.writerow(["run", "Support / year", VALUES["RUN_SUPPORT_RUB_YEAR"], "0.2 FTE"])
    writer.writerow(["run", "Control sample QA / year", money(run_label_cost), f"{summary['run_label_hours_year']} h × 1500 RUB/h"])
    writer.writerow(["run", "Regression and security / year", VALUES["RUN_REGRESSION_SECURITY_RUB_YEAR"], "quarterly"])
    writer.writerow(["run", "Exit test / year", VALUES["RUN_EXIT_TEST_RUB_YEAR"], "annual portability drill"])

with (ROOT / "tco-rate-sensitivity.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rate_rows[0]))
    writer.writeheader()
    writer.writerows(rate_rows)

(ROOT / "tco-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
