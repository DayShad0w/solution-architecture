# MVP Roadmap

![Дорожная карта](diagrams/roadmap.png)

## Четыре контрольные точки

| Точка | Scope и результат | Команда | Recurring инфраструктура + SaaS | Gate для перехода |
| --- | --- | --- | --- | --- |
| **M1 — 12.09.2026** | Walking skeleton двух стран; 20 sellers/1 000 SKU; sandbox PSP/логистики; consent/data policies; Google Play listing track; первые интервью 10–15 sellers | 6 контракторов + CTO/архитектор/продукт | **$2 400/мес.** dev/stage + стартовый production | E2E sandbox, invoice path, две локальные площадки найдены, black-box contract tests, CFO утверждает смету |
| **M2 — 15.10.2026 MVP** | 100 sellers/5 000 SKU; 8/29 функций; production NG+KE; PWA/Android, оплата, уведомления, dashboard; on-call | Те же **6 контракторов**, найм не требуется | **$4 700/мес.** ≤$5k | Нагрузка 2×, restore/DR evidence, 0 critical security/DLP issues, PSP ≤2,5% all-in, CEO/CFO/CTO/DPO go/no-go |
| **M6 — 15.02.2027** | Seller cabinet basic, returns workflow, track & trace, USSD status→assisted order, вторая локальная площадка, ZA readiness; extraction только по триггеру | До 8 инженерных FTE + 3 роли после найма gate | **До $7 500/мес.**, только после отдельного бюджета | Фактическая экономия/нагрузка, 99,95% game day, retention/legal closure, unit cost не растёт быстрее GMV |
| **M12 — 15.08.2027** | До 5 country cells; B2B без собственного кредита; полный seller analytics; расширенный search/API; payment/notification выделены при доказанном bottleneck | Около 12,5 инженерных FTE + 3 роли по TCO | **$13 700/мес.** Год 2 | Каждая страна проходит legal/PSP/DR; ≥3 успешных cutover без rollback; cost/order и error budgets выполняются |

## Что сокращено из списка Product Manager (A4)

Из 29 функций в MVP входят **8**, **21 отложена**. Критерий: функция нужна для сквозного заказа или обязательна по закону/операциям, помещается в capacity 6 контракторов × 8 недель и не требует неподтверждённой лицензии или договора. Поимённый разбор и триггеры возврата отложенных функций — в [feature-prioritization.md](feature-prioritization.md); live, wallet и ML вернутся не раньше M6/M12 по метрикам.

## Восемь недель до запуска

| Недели | Результат | Что не делается |
| --- | --- | --- |
| W1–W2 | Scope freeze, ADR, country policy, skeleton и sandbox, локальные полевые интервью | Нет Kafka/Kubernetes/Oracle и всех 29 функций |
| W3–W4 | Catalog/order/payment/logistics/notify E2E; back office; outbox/inbox; CI/CD; deep links | Нет live, wallet, ML и native iOS |
| W5–W6 | Production hardening, locale packs, images, analytics, on-call runbooks; partner acceptance | Нет новых функций без удаления другого scope |
| W7 | Нагрузочный/3G/security/failover/restore; финансовая и DLP сверка | Нет скрытых manual production changes |
| W8 | Canary по продавцам/городам, репетиция отката, launch readiness | Нет обещания 99,99% и same-day без договора |
| До 15.10 | Буфер только для критических дефектов и go/no-go | Нет добавления нового объёма |

**Откат запуска:** отключить paid acquisition и новые checkout через feature flag, оставить публичный каталог и статус существующих заказов. Все принятые платежи обрабатываются и сверяются до конца; удаление или «откат» финансовых журналов запрещён.

## Assumptions

- Рост команды и превышение $5k после первых шести месяцев требует нового решения CFO; roadmap M6/M12 не является предварительным разрешением расходов.
- Объёмы M6/M12 являются воротами планирования; каждая страна запускается независимо и не получает унаследованное «соответствие» Нигерии.
