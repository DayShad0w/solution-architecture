from __future__ import annotations

import csv
import json
from pathlib import Path

import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Task2"
YEARS = [1, 2, 3, 4, 5]
USERS = [1_000_000, 2_500_000, 5_000_000, 7_500_000, 10_000_000]
ORDERS = [600_000, 2_400_000, 6_000_000, 12_000_000, 20_000_000]
AOV = [30.0, 31.0, 32.0, 33.0, 34.0]
GMV = [orders * aov for orders, aov in zip(ORDERS, AOV)]
PAYMENT_RATE = 0.022
SMS_PER_ORDER = 0.06
WHATSAPP_PER_ORDER = 0.02
LOGISTICS_PER_ORDER = 2.50
RESERVE = 0.10
DISCOUNT_RATE = 0.15
DOWNTIME_MINUTE = 12_000
LAUNCH_ORDERS = 10_000
MONTH12_ORDERS = 100_000


def item(category, name, values, basis):
    return {"category": category, "name": name, "values": values, "basis": basis}


INFRA = "1. Инфраструктура"
SAAS = "2. Лицензии и SaaS"
TEAM = "4. Команда"
ONCE = "5. Разовые затраты и комплаенс"

VARIANTS = {
    "A_Modular": {
        "title": "A — модульный монолит, страновые ячейки",
        "team": "6 контракторов + CTO/архитектор/продукт",
        "weeks": 8,
        "slo": 0.999,
        "reverse_error": 220_000,
        "items": [
            item(INFRA, "Compute: OCI-контейнеры", [12_000, 36_000, 90_000, 180_000, 300_000], "Смета: 2 среды, затем рост по нагрузке"),
            item(INFRA, "PostgreSQL HA и реплики", [8_400, 24_000, 60_000, 120_000, 200_000], "Смета, не коммерческое предложение"),
            item(INFRA, "Объектное хранилище и backup", [3_600, 9_000, 24_000, 48_000, 80_000], "5000 SKU на старте, версии изображений"),
            item(INFRA, "CDN и исходящий трафик", [4_800, 18_000, 48_000, 96_000, 160_000], "AVIF/WebP, адаптивные размеры"),
            item(INFRA, "Outbox / очередь", [1_200, 6_000, 24_000, 60_000, 120_000], "PostgreSQL outbox → NATS/Kafka по триггеру"),
            item(INFRA, "Второй контур / DR в стране", [6_000, 18_000, 48_000, 96_000, 160_000], "Поэтапно; не трансграничный failover ПДн"),
            item(INFRA, "Локальные страновые ячейки", [9_600, 24_000, 60_000, 120_000, 200_000], "Нигерия и Кения, бюджетный резерв"),
            item(SAAS, "Observability", [3_600, 9_600, 24_000, 48_000, 80_000], "OSS + хранение телеметрии"),
            item(SAAS, "CI/CD и артефакты", [2_400, 6_000, 12_000, 24_000, 36_000], "Без годовой предоплаты"),
            item(SAAS, "WAF, секреты и безопасность", [2_400, 7_200, 18_000, 36_000, 60_000], "Смета до выбора провайдера"),
            item(SAAS, "WhatsApp BSP", [1_200, 3_000, 6_000, 12_000, 18_000], "Подписка; сообщения учтены отдельно"),
            item(SAAS, "Прочее ПО", [1_200, 3_600, 9_600, 18_000, 30_000], "Трекер, дизайн, служебные инструменты"),
            item(TEAM, "Разработка", [240_000, 480_000, 840_000, 1_260_000, 1_680_000], "Год 1: 5 контракторов × $48k; далее найм по воротам"),
            item(TEAM, "Platform / SRE", [48_000, 120_000, 240_000, 360_000, 480_000], "Год 1: 1 контрактор × $48k"),
            item(TEAM, "Дежурства и поддержка", [36_000, 60_000, 96_000, 144_000, 192_000], "Компенсация on-call; не второй штат 24/7"),
            item(TEAM, "CTO, архитектура и продукт", [180_000, 240_000, 360_000, 480_000, 600_000], "Существующие роли и последующее усиление"),
            item(ONCE, "Юристы, регистрация и аудит", [40_000, 25_000, 45_000, 60_000, 80_000], "Оценка до заключений локальных консультантов"),
            item(ONCE, "Пентест и security review", [12_000, 18_000, 30_000, 45_000, 60_000], "Ежегодно и перед новыми странами"),
            item(ONCE, "Интеграции и эволюция", [40_000, 180_000, 240_000, 320_000, 400_000], "Год 2 включает $180k выделения модулей"),
            item(ONCE, "Обучение и ввод команды", [12_000, 24_000, 48_000, 72_000, 96_000], "Локальные компетенции и runbooks"),
        ],
    },
    "B_Managed": {
        "title": "B — managed PaaS + локальная зона ПДн",
        "team": "6 контракторов + руководство; меньше platform-работы",
        "weeks": 7,
        "slo": 0.999,
        "reverse_error": 340_000,
        "items": [
            item(INFRA, "Managed compute / PaaS", [15_600, 33_600, 78_000, 156_000, 270_000], "Эластичность в поддерживаемых регионах"),
            item(INFRA, "Managed PostgreSQL", [9_600, 24_000, 54_000, 108_000, 180_000], "Там, где допустимо; локальная БД отдельно"),
            item(INFRA, "Объектное хранилище и backup", [3_600, 9_000, 24_000, 48_000, 80_000], "Тот же объём данных"),
            item(INFRA, "CDN и исходящий трафик", [4_800, 18_000, 48_000, 96_000, 160_000], "Тот же профиль нагрузки"),
            item(INFRA, "Managed очередь", [3_600, 9_600, 24_000, 48_000, 80_000], "Портативный API адаптируется"),
            item(INFRA, "Второй контур / DR", [3_600, 12_000, 36_000, 72_000, 120_000], "Managed replication после legal gate"),
            item(INFRA, "Локальная зона ПДн Нигерии", [4_800, 18_000, 48_000, 96_000, 160_000], "Self-hosted часть не исчезает"),
            item(SAAS, "Observability SaaS", [4_800, 12_000, 30_000, 60_000, 96_000], "Только разрешённая телеметрия"),
            item(SAAS, "CI/CD и артефакты", [2_400, 6_000, 12_000, 24_000, 36_000], "Без годовой предоплаты"),
            item(SAAS, "WAF, секреты и безопасность", [3_600, 9_600, 24_000, 48_000, 80_000], "Managed-надстройки"),
            item(SAAS, "WhatsApp BSP", [1_200, 3_000, 6_000, 12_000, 18_000], "Подписка"),
            item(SAAS, "Прочее ПО", [1_200, 3_600, 9_600, 18_000, 30_000], "Трекер и служебные инструменты"),
            item(TEAM, "Разработка", [240_000, 420_000, 720_000, 1_080_000, 1_440_000], "Меньше собственной платформенной разработки"),
            item(TEAM, "Platform / SRE", [36_000, 96_000, 180_000, 270_000, 360_000], "0,75 FTE в Год 1"),
            item(TEAM, "Дежурства и поддержка", [30_000, 54_000, 84_000, 120_000, 156_000], "Меньше собственной эксплуатации"),
            item(TEAM, "CTO, архитектура и продукт", [180_000, 240_000, 360_000, 480_000, 600_000], "Тот же управленческий контур"),
            item(ONCE, "Переносимость и локальный control plane", [60_000, 120_000, 240_000, 360_000, 480_000], "Ежегодные exit tests и независимый запуск локальной зоны"),
            item(ONCE, "Юристы, регистрация и аудит", [40_000, 25_000, 45_000, 60_000, 80_000], "Общая регуляторная нагрузка"),
            item(ONCE, "Пентест и security review", [12_000, 18_000, 30_000, 45_000, 60_000], "Ежегодно"),
            item(ONCE, "Интеграции и exit engineering", [40_000, 240_000, 300_000, 360_000, 420_000], "Резерв переноса с PaaS и выделения модулей"),
            item(ONCE, "Обучение и ввод команды", [12_000, 24_000, 48_000, 72_000, 96_000], "Локальные компетенции"),
        ],
    },
    "C_Microservices": {
        "title": "C — микросервисы, multi-cloud, Kubernetes и Oracle",
        "team": "16 инженерных FTE + 3 управленческие роли",
        "weeks": 16,
        "slo": 0.9999,
        "reverse_error": 60_000,
        "items": [
            item(INFRA, "Kubernetes multi-cluster compute", [60_000, 144_000, 300_000, 540_000, 840_000], "Три кластера и запас 10 млн пользователей"),
            item(INFRA, "PostgreSQL периферия и реплики", [36_000, 96_000, 240_000, 480_000, 720_000], "Отдельные БД сервисов"),
            item(INFRA, "Объектное хранилище и backup", [12_000, 36_000, 96_000, 192_000, 300_000], "Мультирегиональные копии"),
            item(INFRA, "CDN и сеть между регионами", [12_000, 36_000, 96_000, 192_000, 300_000], "Сквозной трафик и egress"),
            item(INFRA, "Kafka / service mesh", [36_000, 96_000, 240_000, 480_000, 720_000], "Собственная эксплуатация"),
            item(INFRA, "Active-active DR", [48_000, 120_000, 300_000, 600_000, 900_000], "Второй регион и резерв мощности"),
            item(INFRA, "On-prem нигерийский кластер", [36_000, 96_000, 240_000, 480_000, 720_000], "Узлы, сеть и обслуживание"),
            item(SAAS, "Observability полного стека", [24_000, 60_000, 144_000, 288_000, 480_000], "Метрики, логи и трассы 40–50 сервисов"),
            item(SAAS, "CI/CD, GitOps и registry", [12_000, 24_000, 48_000, 72_000, 120_000], "Несколько кластеров"),
            item(SAAS, "WAF, секреты и безопасность", [18_000, 48_000, 120_000, 240_000, 360_000], "Распределённый периметр"),
            item(SAAS, "WhatsApp BSP", [1_200, 3_000, 6_000, 12_000, 18_000], "Подписка"),
            item(SAAS, "Прочее ПО", [12_000, 24_000, 48_000, 96_000, 144_000], "Инструменты распределённых команд"),
            item(SAAS, "Oracle licence + support — резерв", [150_000, 180_000, 240_000, 300_000, 360_000], "Только бюджетное допущение; обязательна оферта"),
            item(TEAM, "Разработка распределённых сервисов", [720_000, 1_440_000, 2_400_000, 3_360_000, 4_320_000], "Год 1: 12 FTE × $60k"),
            item(TEAM, "Platform / SRE / DBA", [288_000, 576_000, 960_000, 1_344_000, 1_728_000], "Год 1: 4 FTE × $72k"),
            item(TEAM, "Дежурства и поддержка", [96_000, 144_000, 216_000, 288_000, 360_000], "Расширенное покрытие"),
            item(TEAM, "CTO, архитектура и продукт", [252_000, 360_000, 540_000, 720_000, 900_000], "Три роли × $84k в Год 1"),
            item(ONCE, "Юристы, регистрация и аудит", [60_000, 50_000, 80_000, 100_000, 120_000], "Более сложный трансграничный ландшафт"),
            item(ONCE, "Пентест и security review", [30_000, 60_000, 90_000, 120_000, 150_000], "Больше поверхности атаки"),
            item(ONCE, "Миграции и интеграции", [120_000, 120_000, 240_000, 360_000, 480_000], "Начальная распределённая поставка"),
            item(ONCE, "Обучение и ввод команды", [60_000, 120_000, 180_000, 240_000, 300_000], "Kubernetes, Oracle, mesh и on-call"),
        ],
    },
}


def sums_by_category(variant):
    result = {category: [0.0] * 5 for category in (INFRA, SAAS, TEAM, ONCE)}
    for row in variant["items"]:
        for index, value in enumerate(row["values"]):
            result[row["category"]][index] += value
    return result


def calculate_variant(variant):
    categories = sums_by_category(variant)
    transactions = []
    for index in range(5):
        transactions.append(
            GMV[index] * PAYMENT_RATE
            + ORDERS[index] * (SMS_PER_ORDER + WHATSAPP_PER_ORDER + LOGISTICS_PER_ORDER)
        )
    base = []
    reserve = []
    direct = []
    controllable = []
    for index in range(5):
        fixed = sum(categories[category][index] for category in categories)
        base.append(fixed + transactions[index])
        reserve.append((fixed + transactions[index]) * RESERVE)
        direct.append((fixed + transactions[index]) * (1 + RESERVE))
        controllable.append(fixed * (1 + RESERVE))
    npv = sum(value / ((1 + DISCOUNT_RATE) ** index) for index, value in enumerate(direct))
    downtime = [(1 - variant["slo"]) * 525_600 * DOWNTIME_MINUTE for _ in YEARS]
    return {
        "categories": categories,
        "transactions": transactions,
        "base": base,
        "reserve": reserve,
        "direct": direct,
        "controllable": controllable,
        "downtime": downtime,
        "direct_5y": sum(direct),
        "controllable_5y": sum(controllable),
        "npv_5y": npv,
        "downtime_5y": sum(downtime),
    }


CALCULATIONS = {name: calculate_variant(variant) for name, variant in VARIANTS.items()}
RIGHTSIZED_50K = {
    INFRA: 36_000,
    SAAS: 10_800,
    TEAM: 504_000,
    ONCE: 104_000,
}
DOWNSIDE_ORDERS = 60_000
DOWNSIDE_GMV = DOWNSIDE_ORDERS * AOV[0]
DOWNSIDE_TRANSACTIONS = DOWNSIDE_GMV * PAYMENT_RATE + DOWNSIDE_ORDERS * (
    SMS_PER_ORDER + WHATSAPP_PER_ORDER + LOGISTICS_PER_ORDER
)
DOWNSIDE_A_YEAR1 = (sum(RIGHTSIZED_50K.values()) + DOWNSIDE_TRANSACTIONS) * (1 + RESERVE)
C_FIXED_YEAR1 = sum(CALCULATIONS["C_Microservices"]["categories"][category][0] for category in (INFRA, SAAS, TEAM, ONCE))
DOWNSIDE_C_YEAR1 = (C_FIXED_YEAR1 + DOWNSIDE_TRANSACTIONS) * (1 + RESERVE)
OVERSPEND_YEAR1 = DOWNSIDE_C_YEAR1 - DOWNSIDE_A_YEAR1

AVAILABILITY = []
previous_slo = None
for slo, incremental_cost in [(0.999, 0), (0.9995, 36_000), (0.9999, 180_000), (0.99999, 780_000)]:
    minutes = (1 - slo) * 525_600
    exposure = minutes * DOWNTIME_MINUTE
    AVAILABILITY.append({
        "slo": slo,
        "minutes_year": minutes,
        "exposure_year": exposure,
        "incremental_cost_year": incremental_cost,
        "avoided_exposure_vs_previous": None if previous_slo is None else exposure - (1 - previous_slo) * 525_600 * DOWNTIME_MINUTE,
    })
    previous_slo = slo
for index, row in enumerate(AVAILABILITY):
    if index:
        row["avoided_exposure_vs_previous"] = AVAILABILITY[index - 1]["exposure_year"] - row["exposure_year"]
        row["incremental_vs_previous"] = row["incremental_cost_year"] - AVAILABILITY[index - 1]["incremental_cost_year"]
    else:
        row["incremental_vs_previous"] = None


def money(value):
    return round(value, 2)


def variable_per_order(year_index):
    return AOV[year_index] * PAYMENT_RATE + SMS_PER_ORDER + WHATSAPP_PER_ORDER + LOGISTICS_PER_ORDER


def run_rate_cost_per_order(name, month12=False):
    calc = CALCULATIONS[name]
    index = 1 if month12 else 0
    orders = MONTH12_ORDERS if month12 else LAUNCH_ORDERS
    fixed_month = sum(calc["categories"][category][index] for category in (INFRA, SAAS, TEAM)) / 12
    return (variable_per_order(index) + fixed_month / orders) * (1 + RESERVE)


summary = {
    "model": {
        "currency": "USD",
        "years": YEARS,
        "users_end_year": USERS,
        "scale_requirement_status": "A5 EN concurrent-capable / RU 10 млн: метрика не согласована; TCO не доказывает поддержку 10 млн одновременных",
        "orders_year": ORDERS,
        "aov": AOV,
        "gmv": GMV,
        "payment_rate": PAYMENT_RATE,
        "sms_per_order": SMS_PER_ORDER,
        "whatsapp_per_order": WHATSAPP_PER_ORDER,
        "logistics_per_order": LOGISTICS_PER_ORDER,
        "reserve": RESERVE,
        "discount_rate": DISCOUNT_RATE,
        "downtime_minute_investor_estimate": DOWNTIME_MINUTE,
        "availability_loss_in_primary_tco": False,
        "launch_orders_month": LAUNCH_ORDERS,
        "month12_orders_month": MONTH12_ORDERS,
    },
    "variants": {},
    "downside_50k": {
        "orders_year_assumption": DOWNSIDE_ORDERS,
        "right_sized_modular_year1": money(DOWNSIDE_A_YEAR1),
        "oversized_microservices_year1": money(DOWNSIDE_C_YEAR1),
        "avoidable_increment_year1": money(OVERSPEND_YEAR1),
        "static_five_year_increment": money(OVERSPEND_YEAR1 * 5),
        "interpretation": "Верхняя оценка избыточных фиксированных затрат; не бухгалтерская величина безвозвратных потерь",
    },
    "availability": AVAILABILITY,
}
for name, variant in VARIANTS.items():
    calc = CALCULATIONS[name]
    summary["variants"][name] = {
        "title": variant["title"],
        "team": variant["team"],
        "weeks_to_mvp": variant["weeks"],
        "direct_tco_5y": money(calc["direct_5y"]),
        "controllable_tco_5y": money(calc["controllable_5y"]),
        "npv_direct_5y": money(calc["npv_5y"]),
        "year1_recurring_monthly": money((calc["categories"][INFRA][0] + calc["categories"][SAAS][0]) / 12),
        "year1_tco_per_order": money(calc["direct"][0] / ORDERS[0]),
        "year5_tco_per_order": money(calc["direct"][4] / ORDERS[4]),
        "launch_run_rate_per_order": money(run_rate_cost_per_order(name)),
        "month12_run_rate_per_order": money(run_rate_cost_per_order(name, True)),
        "downtime_exposure_5y_not_in_tco": money(calc["downtime_5y"]),
        "reverse_error_direct": variant["reverse_error"],
        "annual_direct_by_year": [money(value) for value in calc["direct"]],
        "annual_controllable_by_year": [money(value) for value in calc["controllable"]],
        "annual_transactions": [money(value) for value in calc["transactions"]],
    }

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "tco-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

with (OUT / "tco-assumptions.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["type", "parameter", "value", "unit", "basis"])
    for index in range(5):
        writer.writerow(["assumption", f"active_users_y{index + 1}", USERS[index], "users", "Сценарий затрат, не НФТ; concurrent-capable из A5 требует CTO gate"])
        writer.writerow(["assumption", f"orders_y{index + 1}", ORDERS[index], "orders/year", "Сценарий планирования; подтверждается воронкой"])
        writer.writerow(["assumption", f"aov_y{index + 1}", AOV[index], "USD", "Сметное допущение"])
    for row in [
        ("case", "recurring_budget_first_6m", 5000, "USD/month", "A6, письмо CFO"),
        ("case", "contractors_until_december", 6, "people", "A6, заморозка найма"),
        ("assumption", "payment_all_in", PAYMENT_RATE, "share GMV", "Целевой договорной cap; go-live только при подтверждении"),
        ("assumption", "sms_per_order", SMS_PER_ORDER, "USD/order", "Два транзакционных SMS по $0,03"),
        ("assumption", "whatsapp_per_order", WHATSAPP_PER_ORDER, "USD/order", "Средний сценарий, тарифы BSP обязательны"),
        ("assumption", "logistics_per_order", LOGISTICS_PER_ORDER, "USD/order", "Средневзвешенная смета, не оферта Sendbox/Sendy"),
        ("assumption", "contingency", RESERVE, "share", "Резерв на неопределённость"),
        ("assumption", "discount_rate", DISCOUNT_RATE, "rate/year", "Ставка стартапа для NPV затрат"),
        ("case", "downtime_minute", DOWNTIME_MINUTE, "USD/minute", "A1/A7, оценка инвестора; не подтверждённый expected loss"),
        ("assumption", "downside_users", 50_000, "users", "Сценарий CFO"),
        ("assumption", "downside_orders", DOWNSIDE_ORDERS, "orders/year", "1,2 заказа на пользователя в год"),
    ]:
        writer.writerow(row)

workbook = xlsxwriter.Workbook(OUT / "tco-model.xlsx")
workbook.set_properties({
    "title": "Africa Delivery — пятилетняя TCO трёх архитектурных вариантов",
    "subject": "ADR-001 и финансовое решение",
    "author": "Africa Delivery Architecture",
    "comments": "Все несметные значения являются допущениями; проверять до закупки",
})
workbook.set_calc_mode("auto")
colors = {
    "navy": "#17324D", "blue": "#1F5A7A", "teal": "#0B7285", "light": "#EAF2F8",
    "yellow": "#FFF2CC", "green": "#1B7F4D", "red": "#B42318", "grey": "#667085",
}
fmt = {
    "title": workbook.add_format({"bold": True, "font_size": 18, "font_color": colors["navy"]}),
    "subtitle": workbook.add_format({"font_size": 10, "font_color": colors["grey"], "text_wrap": True}),
    "header": workbook.add_format({"bold": True, "font_color": "white", "bg_color": colors["navy"], "border": 1, "text_wrap": True, "valign": "vcenter"}),
    "section": workbook.add_format({"bold": True, "font_color": colors["navy"], "bg_color": colors["light"], "top": 1}),
    "text": workbook.add_format({"text_wrap": True, "valign": "top"}),
    "input": workbook.add_format({"bg_color": colors["yellow"], "font_color": "#175CD3", "num_format": "#,##0.00", "border": 1}),
    "money": workbook.add_format({"num_format": "$#,##0", "border": 1}),
    "money2": workbook.add_format({"num_format": "$#,##0.00", "border": 1}),
    "formula": workbook.add_format({"num_format": "$#,##0", "bold": True, "top": 1}),
    "percent": workbook.add_format({"num_format": "0.00%", "border": 1}),
    "note": workbook.add_format({"font_color": colors["grey"], "font_size": 9, "text_wrap": True, "valign": "top"}),
    "good": workbook.add_format({"font_color": colors["green"], "bold": True}),
    "bad": workbook.add_format({"font_color": colors["red"], "bold": True}),
    "number": workbook.add_format({"num_format": "#,##0", "border": 1}),
}

assump = workbook.add_worksheet("Допущения")
assump.hide_gridlines(2)
assump.set_column("A:A", 3)
assump.set_column("B:B", 38)
assump.set_column("C:G", 16)
assump.set_column("H:H", 62)
assump.write("B2", "Допущения TCO — Africa Delivery", fmt["title"])
assump.merge_range("B3:H3", "Жёлтые ячейки — сценарные допущения, не факты рынка. Лимит CFO исправлен на $5 000/мес.: ошибочный ориентир $9 000 из шаблона не применяется.", fmt["subtitle"])
headers = ["Показатель"] + [f"Год {year}" for year in YEARS] + ["Основание"]
for col, value in enumerate(headers, 1):
    assump.write(5, col, value, fmt["header"])
for row_index, (label, values, basis, number_format) in enumerate([
    ("Активные пользователи, конец года", USERS, "Сценарий затрат, не НФТ; A5 concurrent-capable требует CTO gate", "number"),
    ("Заказы в год", ORDERS, "Год 1: 10 тыс. в месяц запуска → 100 тыс. к M12; 600 тыс. за год", "number"),
    ("Средний чек, $", AOV, "Допущение для GMV и комиссий", "money2"),
], 6):
    assump.write(row_index, 1, label, fmt["text"])
    for index, value in enumerate(values):
        assump.write_number(row_index, index + 2, value, fmt["input"] if number_format != "number" else fmt["number"])
    assump.write(row_index, 7, basis, fmt["note"])
assump.write(9, 1, "GMV, $", fmt["section"])
for index in range(5):
    col = chr(ord("C") + index)
    assump.write_formula(9, index + 2, f"={col}8*{col}9", fmt["money"], GMV[index])
assump.write(9, 7, "Заказы × средний чек", fmt["note"])
financial = [
    ("Инфляция затрат", 0.06, "Справочно; годовые сметы уже номинальные"),
    ("Рост ФОТ", 0.08, "Справочно; штат и ставки пересматриваются по воротам"),
    ("Ставка дисконтирования", DISCOUNT_RATE, "NPV только денежных затрат"),
    ("Резерв", RESERVE, "На блоки 1–5"),
    ("Лимит recurring первые 6 месяцев, $/мес", 5000, "A6: включает compute, БД, CDN, monitoring и SaaS"),
    ("Цена минуты простоя по инвестору, $", DOWNTIME_MINUTE, "A1/A7; не считать подтверждённым expected loss"),
    ("Платёжная комиссия all-in", PAYMENT_RATE, "Цель договора ≤2,5%; go-live gate"),
    ("SMS на заказ, $", SMS_PER_ORDER, "Два сообщения по $0,03"),
    ("WhatsApp на заказ, $", WHATSAPP_PER_ORDER, "Средняя оценка"),
    ("Логистика на заказ, $", LOGISTICS_PER_ORDER, "Pass-through; не прибыль платформы"),
    ("Заказы в месяц запуска", LAUNCH_ORDERS, "Сценарий run-rate"),
    ("Заказы в M12", MONTH12_ORDERS, "Сценарий run-rate; используется cost base Года 2"),
]
assump.write(12, 1, "Финансовые параметры", fmt["section"])
for row_index, (label, value, basis) in enumerate(financial, 13):
    assump.write(row_index, 1, label, fmt["text"])
    if 0 < value < 1:
        assump.write_number(row_index, 2, value, fmt["percent"])
    else:
        assump.write_number(row_index, 2, value, fmt["input"])
    assump.write(row_index, 7, basis, fmt["note"])
assump.freeze_panes(6, 2)

variant_metric_rows = {}
for sheet_name, variant in VARIANTS.items():
    calc = CALCULATIONS[sheet_name]
    sheet = workbook.add_worksheet(sheet_name)
    sheet.hide_gridlines(2)
    sheet.set_column("A:A", 3)
    sheet.set_column("B:B", 35)
    sheet.set_column("C:C", 25)
    sheet.set_column("D:H", 15)
    sheet.set_column("I:I", 17)
    sheet.set_column("J:J", 55)
    sheet.write("B2", variant["title"], fmt["title"])
    sheet.merge_range("B3:J3", f"Срок MVP: {variant['weeks']} недель; {variant['team']}. Годовые желтые значения — номинальные сметы. TCO не включает риск простоя; он показан отдельно.", fmt["subtitle"])
    headers = ["Статья", "Группа", "Год 1", "Год 2", "Год 3", "Год 4", "Год 5", "Итого", "Источник / допущение"]
    for col, value in enumerate(headers, 1):
        sheet.write(5, col, value, fmt["header"])
    row_map = {}
    current_row = 6
    for category in (INFRA, SAAS, TEAM, ONCE):
        sheet.write(current_row, 1, category, fmt["section"])
        current_row += 1
        category_rows = []
        for row in [entry for entry in variant["items"] if entry["category"] == category]:
            sheet.write(current_row, 1, row["name"], fmt["text"])
            sheet.write(current_row, 2, category, fmt["note"])
            for index, value in enumerate(row["values"]):
                sheet.write_number(current_row, index + 3, value, fmt["input"])
            excel_row = current_row + 1
            sheet.write_formula(current_row, 8, f"=SUM(D{excel_row}:H{excel_row})", fmt["money"], sum(row["values"]))
            sheet.write(current_row, 9, row["basis"], fmt["note"])
            row_map[(category, row["name"])] = current_row
            category_rows.append(current_row)
            current_row += 1
        sheet.write(current_row, 1, f"Итого: {category}", fmt["section"])
        for index in range(5):
            col = chr(ord("D") + index)
            formulas = "+".join(f"{col}{row + 1}" for row in category_rows)
            sheet.write_formula(current_row, index + 3, f"={formulas}", fmt["formula"], calc["categories"][category][index])
        total_row = current_row
        row_map[(category, "TOTAL")] = total_row
        current_row += 1
    trans_row = current_row
    sheet.write(current_row, 1, "3. Транзакционные расходы Buy/Partner", fmt["section"])
    current_row += 1
    for label, rate, values, basis in [
        ("Платёжные провайдеры", PAYMENT_RATE, [GMV[i] * PAYMENT_RATE for i in range(5)], "2,2% GMV; целевой договорной cap"),
        ("SMS", SMS_PER_ORDER, [ORDERS[i] * SMS_PER_ORDER for i in range(5)], "$0,06 на заказ"),
        ("WhatsApp", WHATSAPP_PER_ORDER, [ORDERS[i] * WHATSAPP_PER_ORDER for i in range(5)], "$0,02 на заказ"),
        ("Логистические партнёры", LOGISTICS_PER_ORDER, [ORDERS[i] * LOGISTICS_PER_ORDER for i in range(5)], "$2,50 на заказ; смета, не оферта"),
    ]:
        sheet.write(current_row, 1, label, fmt["text"])
        sheet.write(current_row, 2, "3. Транзакции", fmt["note"])
        for index, value in enumerate(values):
            sheet.write_number(current_row, index + 3, value, fmt["money"])
        sheet.write_formula(current_row, 8, f"=SUM(D{current_row + 1}:H{current_row + 1})", fmt["money"], sum(values))
        sheet.write(current_row, 9, basis, fmt["note"])
        current_row += 1
    for index in range(5):
        col = chr(ord("D") + index)
        sheet.write_formula(trans_row, index + 3, f"=SUM({col}{trans_row + 2}:{col}{current_row})", fmt["formula"], calc["transactions"][index])
    sheet.write_formula(trans_row, 8, f"=SUM(D{trans_row + 1}:H{trans_row + 1})", fmt["formula"], sum(calc["transactions"]))
    base_row = current_row
    sheet.write(current_row, 1, "База блоков 1–5", fmt["section"])
    reserve_row = current_row + 1
    direct_row = current_row + 2
    controllable_row = current_row + 3
    downtime_row = current_row + 4
    npv_row = current_row + 5
    launch_cost_row = current_row + 7
    month12_cost_row = current_row + 8
    five_year_cost_row = current_row + 9
    recurring_row = current_row + 10
    for index in range(5):
        col = chr(ord("D") + index)
        category_total_rows = [row_map[(category, "TOTAL")] + 1 for category in (INFRA, SAAS, TEAM, ONCE)]
        fixed_formula = "+".join(f"{col}{row}" for row in category_total_rows)
        sheet.write_formula(base_row, index + 3, f"={fixed_formula}+{col}{trans_row + 1}", fmt["formula"], calc["base"][index])
        sheet.write_formula(reserve_row, index + 3, f"={col}{base_row + 1}*'Допущения'!$C$17", fmt["money"], calc["reserve"][index])
        sheet.write_formula(direct_row, index + 3, f"={col}{base_row + 1}+{col}{reserve_row + 1}", fmt["formula"], calc["direct"][index])
        sheet.write_formula(controllable_row, index + 3, f"=({fixed_formula})*(1+'Допущения'!$C$17)", fmt["money"], calc["controllable"][index])
        sheet.write_formula(downtime_row, index + 3, f"=(1-{variant['slo']})*525600*'Допущения'!$C$19", fmt["money"], calc["downtime"][index])
        sheet.write_formula(npv_row, index + 3, f"={col}{direct_row + 1}/(1+'Допущения'!$C$16)^{index}", fmt["money"], calc["direct"][index] / ((1 + DISCOUNT_RATE) ** index))
    for row, label, values in [
        (base_row, "База блоков 1–5", calc["base"]),
        (reserve_row, "Резерв 10%", calc["reserve"]),
        (direct_row, "ИТОГО прямой TCO", calc["direct"]),
        (controllable_row, "Контролируемый TCO без pass-through", calc["controllable"]),
        (downtime_row, "Exposure простоя — не входит в TCO", calc["downtime"]),
        (npv_row, "Дисконтированный прямой TCO", [calc["direct"][i] / ((1 + DISCOUNT_RATE) ** i) for i in range(5)]),
    ]:
        sheet.write(row, 1, label, fmt["section"] if row not in (direct_row,) else fmt["formula"])
        sheet.write_formula(row, 8, f"=SUM(D{row + 1}:H{row + 1})", fmt["formula"], sum(values))
    sheet.write(launch_cost_row, 1, "Run-rate на заказ в месяц запуска", fmt["section"])
    launch_formula = (
        f"=(1+'Допущения'!$C$17)*(('Допущения'!$C$9*'Допущения'!$C$20+SUM('Допущения'!$C$21:$C$23))"
        f"+(D{row_map[(INFRA, 'TOTAL')] + 1}+D{row_map[(SAAS, 'TOTAL')] + 1}+D{row_map[(TEAM, 'TOTAL')] + 1})/12/'Допущения'!$C$24)"
    )
    sheet.write_formula(launch_cost_row, 3, launch_formula, fmt["money2"], run_rate_cost_per_order(sheet_name))
    sheet.write(month12_cost_row, 1, "Run-rate на заказ в M12", fmt["section"])
    month12_formula = (
        f"=(1+'Допущения'!$C$17)*(('Допущения'!$D$9*'Допущения'!$C$20+SUM('Допущения'!$C$21:$C$23))"
        f"+(E{row_map[(INFRA, 'TOTAL')] + 1}+E{row_map[(SAAS, 'TOTAL')] + 1}+E{row_map[(TEAM, 'TOTAL')] + 1})/12/'Допущения'!$C$25)"
    )
    sheet.write_formula(month12_cost_row, 3, month12_formula, fmt["money2"], run_rate_cost_per_order(sheet_name, True))
    sheet.write(five_year_cost_row, 1, "Прямой TCO на заказ за 5 лет", fmt["section"])
    sheet.write_formula(five_year_cost_row, 3, f"=I{direct_row + 1}/SUM('Допущения'!C8:G8)", fmt["money2"], calc["direct_5y"] / sum(ORDERS))
    sheet.write(recurring_row, 1, "Recurring Год 1, $/мес", fmt["section"])
    recurring = (calc["categories"][INFRA][0] + calc["categories"][SAAS][0]) / 12
    sheet.write_formula(recurring_row, 3, f"=(D{row_map[(INFRA, 'TOTAL')] + 1}+D{row_map[(SAAS, 'TOTAL')] + 1})/12", fmt["money2"], recurring)
    sheet.write_formula(recurring_row, 4, f'=IF(D{recurring_row + 1}<=5000,"В лимите CFO","ПРЕВЫШЕНИЕ")', fmt["good"] if recurring <= 5000 else fmt["bad"], "В лимите CFO" if recurring <= 5000 else "ПРЕВЫШЕНИЕ")
    sheet.freeze_panes(6, 3)
    sheet.autofilter(5, 1, current_row - 1, 9)
    variant_metric_rows[sheet_name] = {
        "direct": direct_row,
        "controllable": controllable_row,
        "npv": npv_row,
        "launch": launch_cost_row,
        "month12": month12_cost_row,
        "recurring": recurring_row,
    }

compare = workbook.add_worksheet("Сравнение")
compare.hide_gridlines(2)
compare.set_column("A:A", 3)
compare.set_column("B:B", 43)
compare.set_column("C:E", 24)
compare.set_column("F:F", 58)
compare.write("B2", "Сравнение архитектурных вариантов", fmt["title"])
compare.merge_range("B3:F3", "Прямой TCO включает людей, инфраструктуру, SaaS, комплаенс и pass-through транзакции. Контролируемый TCO исключает платежи/SMS/WhatsApp/логистику и поэтому лучше показывает влияние архитектурного стиля.", fmt["subtitle"])
for col, value in enumerate(["Метрика", "A — монолит", "B — managed", "C — микросервисы", "Комментарий"], 1):
    compare.write(5, col, value, fmt["header"])
metric_definitions = [
    ("Прямой TCO, 5 лет", "direct_tco_5y", "money", "Основная полная стоимость; exposure простоя исключён"),
    ("Контролируемый TCO, 5 лет", "controllable_tco_5y", "money", "Блоки 1, 2, 4, 5 + резерв"),
    ("NPV прямого TCO", "npv_direct_5y", "money", "Дисконтирование 15%"),
    ("Recurring Год 1, $/мес", "year1_recurring_monthly", "money2", "Лимит $5 000 включает SaaS"),
    ("Run-rate на заказ, запуск", "launch_run_rate_per_order", "money2", "10 тыс. заказов/мес.; без разовых затрат"),
    ("Run-rate на заказ, M12", "month12_run_rate_per_order", "money2", "100 тыс. заказов/мес.; cost base Года 2"),
    ("TCO на заказ, Год 1", "year1_tco_per_order", "money2", "Включая разовые затраты и резерв"),
    ("TCO на заказ, Год 5", "year5_tco_per_order", "money2", "Эффект масштаба"),
    ("Срок MVP, недель", "weeks_to_mvp", "number", "C не успевает к 15 октября"),
    ("Прямые затраты на reverse error, $", "reverse_error_direct", "money", "Выделение/перенос при быстром росте; не потеря выручки"),
]
for row_index, (label, key, format_name, note) in enumerate(metric_definitions, 6):
    compare.write(row_index, 1, label, fmt["text"])
    for variant_index, name in enumerate(VARIANTS):
        value = summary["variants"][name][key]
        compare.write_number(row_index, variant_index + 2, value, fmt[format_name])
    compare.write(row_index, 5, note, fmt["note"])
chart = workbook.add_chart({"type": "column"})
chart.add_series({
    "name": "Контролируемый TCO, 5 лет",
    "categories": "='Сравнение'!$C$6:$E$6",
    "values": "='Сравнение'!$C$8:$E$8",
    "fill": {"color": colors["teal"]},
    "data_labels": {"value": True, "num_format": "$0.0,,\"M\""},
})
chart.set_title({"name": "Стоимость, которую меняет архитектура"})
chart.set_y_axis({"num_format": "$0,,\"M\""})
chart.set_legend({"none": True})
chart.set_style(10)
compare.insert_chart("B20", chart, {"x_scale": 1.55, "y_scale": 1.25})

scenarios = workbook.add_worksheet("Сценарии")
scenarios.hide_gridlines(2)
scenarios.set_column("A:A", 3)
scenarios.set_column("B:B", 32)
scenarios.set_column("C:F", 23)
scenarios.set_column("G:G", 58)
scenarios.write("B2", "Сценарии ошибки и доступности", fmt["title"])
scenarios.merge_range("B3:G3", "Сценарий 50 тыс. пользователей = 60 тыс. заказов/год. Избыточные затраты — разница с right-sized монолитом, а не доказанная бухгалтерская потеря. Exposure простоя — верхняя оценка при $12k/мин, не ожидаемый убыток.", fmt["subtitle"])
for col, value in enumerate(["Показатель", "A right-sized", "C oversized", "Разница", "5 лет без роста", "Интерпретация"], 1):
    scenarios.write(5, col, value, fmt["header"])
scenarios.write(6, 1, "TCO Год 1 при 50 тыс. пользователей", fmt["text"])
for col, value in [(2, DOWNSIDE_A_YEAR1), (3, DOWNSIDE_C_YEAR1), (4, OVERSPEND_YEAR1), (5, OVERSPEND_YEAR1 * 5)]:
    scenarios.write_number(6, col, value, fmt["money"])
scenarios.write(6, 6, "У C неоправданные при этом объёме multi-cloud, Oracle и 19 FTE", fmt["note"])
for col, value in enumerate(["SLO", "Минут/год", "Exposure/год", "Доп. cost/год от 99,9%", "Avoided exposure от шага", "Вывод"], 1):
    scenarios.write(9, col, value, fmt["header"])
for row_index, row in enumerate(AVAILABILITY, 10):
    scenarios.write_number(row_index, 1, row["slo"], workbook.add_format({"num_format": "0.000%"}))
    scenarios.write_number(row_index, 2, row["minutes_year"], fmt["number"])
    scenarios.write_number(row_index, 3, row["exposure_year"], fmt["money"])
    scenarios.write_number(row_index, 4, row["incremental_cost_year"], fmt["money"])
    if row["avoided_exposure_vs_previous"] is not None:
        scenarios.write_number(row_index, 5, row["avoided_exposure_vs_previous"], fmt["money"])
    conclusion = ["База MVP", "Переход после подтверждения второй площадки", "Цель при финансировании", "Не оправдано: +$600k > $567 648 avoided exposure"][row_index - 10]
    scenarios.write(row_index, 6, conclusion, fmt["note"])
scenarios.write(16, 1, "Build vs Partner: платёжная оркестрация", fmt["section"])
scenarios.merge_range("B18:G20", "Собственная разработка: 4 инженера × 6 мес. × $48k/год = $96k + комплаенс $60k + run $72k/год. При экономии 0,3 п.п. GMV пороговая экономия $300k/год достигается при GMV $100M/год. До подтверждённого объёма лицензированный партнёр обязателен; разработка не устраняет PSP fee и лицензирование.", fmt["text"])
scenarios.write(22, 1, "Build vs Partner: логистический движок", fmt["section"])
scenarios.merge_range("B24:G26", "Разработка: $96k build + $72k/год run/infra. Гипотеза 5% экономии на $2,50/заказ даёт $300k/год при 2,4M заказов. Решение пересматривается после M6 только при ≥2M заказов/год и подтверждённой экономии на пилоте; собственные курьеры и лицензирование в эту оценку не входят.", fmt["text"])

sources = workbook.add_worksheet("Источники")
sources.hide_gridlines(2)
sources.set_column("A:A", 3)
sources.set_column("B:B", 24)
sources.set_column("C:C", 100)
sources.write("B2", "Происхождение данных", fmt["title"])
source_rows = [
    ("A1/A7", "15 октября, $12k/мин, продавцам в тот же день, локализация, низкая стоимость"),
    ("A2", "1 млн заявлено маркетингом, mobile-first, дорогой трафик, USSD/SMS, 410 тыс. купленных номеров"),
    ("A3", "Предварительные юридические замечания; партнёрская модель платежей; ответ через 4–6 недель"),
    ("A4", "29 функций, все ошибочно отмечены P0; собственная логистика обсуждается"),
    ("A5", "EN 10M concurrent-capable / RU 10 млн; Kubernetes/Oracle/40–50 сервисов/multi-cloud; метрика требует CTO gate"),
    ("A6", "$5k/мес. recurring, шесть контракторов, нет предоплат, ≤2,5% GMV all-in"),
    ("Расчёт", "Все годовые cost lines, AOV, заказы и latency — сценарные допущения, не предложения поставщиков"),
    ("Методика", "TCO включает резерв 10%; exposure простоя и opportunity cost не смешиваются с денежными затратами"),
]
for row_index, (source, text) in enumerate(source_rows, 4):
    sources.write(row_index, 1, source, fmt["section"])
    sources.write(row_index, 2, text, fmt["text"])

compare.activate()
workbook.close()
print(json.dumps(summary, ensure_ascii=False, indent=2))
