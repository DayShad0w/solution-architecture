# Transition Architecture

## Эволюция без переписывания

| Измерение | Сейчас → M1 | MVP M2 | M6 | M12 |
| --- | --- | --- | --- | --- |
| **Product** | Walking skeleton, 20 sellers, sandbox | 8/29, 100 sellers/5 000 SKU | Seller cabinet, returns, USSD status/assisted order | 5 стран, B2B, расширенный search/API |
| **Application** | Один Go modular monolith + workers | Тот же release, изолированные module resource pools | Payment/Notification выделяются только по bottleneck | Catalog/search/payment/notification независимы там, где это оправдано |
| **Data** | Country schemas и data contracts | PostgreSQL country cell, outbox/inbox, read model | Отдельные credentials и read stores; миграция hotspots через CDC | Database-per-Service только у выделенных владельцев; нет shared writer |
| **Integration** | REST + sandbox adapters | Idempotent API, durable webhooks, outbox/DLQ | Более высокий throughput; упрощённый брокер по необходимости | Kafka только при доказанных требованиях throughput/retention/replay |
| **Infrastructure** | OCI + IaC, dev/stage | Два app nodes, HA DB, backup и локальные observability | Вторая площадка в стране, DR drills, capacity autoscale | Certified Kubernetes при ≥5 deployables и ≥2 platform FTE |
| **Resilience** | Синтетика и базовые runbooks | SLO 99,9%, RTO 60/RPO 5 регион | 99,95% после DR evidence | 99,99% только утверждённого критического контура |
| **Data governance** | Classification и local-only default | Consent, retention jobs, DLP/egress evidence | Разрешённые анонимные продукты после legal gate | Единая policy-as-code для пяти стран |
| **Team** | 6 контракторов + 3 роли | Те же | До 8 инженерных FTE по gate | До 12,5 инженерных FTE и доменные владельцы |
| **Recurring** | $2 400/мес. | $4 700/мес. | До $7 500 после budget gate | $13 700 по TCO Года 2 |

## Последовательность выделения модуля

1. **Доказать проблему:** 2 недели метрик по latency, ресурсу, ownership и независимому SLO. Рост сам по себе не является причиной.
2. **Зафиксировать контракт:** API/event schema, data owner, idempotency, retention и threat model остаются обратно совместимыми.
3. **Развернуть новый сервис рядом:** сначала read-only/ shadow, без изменения старого writer; отдельная БД и credentials.
4. **Backfill + CDC:** восстановить историю из проверенной копии, затем догнать изменения; контрольные суммы и replay обязательны.
5. **Shadow read:** сравнить ответы и нагрузку; исправить скрытые межмодульные SQL до cutover.
6. **Single-writer cutover:** feature flag переводит запись на новый сервис по одной cohort. Старый writer закрывается до начала записи нового.
7. **Проверка и откат:** финансовая/данных сверка, SLO, runbook и обратная дельта в период обратимости. Без обратной дельты старый master не включается на запись.
8. **Демонтаж:** только после отсутствия consumers и успешного restore; одновременно выделяется не более одного модуля.

## Триггеры, а не календарный распил

- **Payment:** независимый SLO невозможно обеспечить в общем процессе, либо платёжная нагрузка занимает >40% ресурса после оптимизации.
- **Catalog/Search:** p99 нарушен из-за OLTP, DB read >70%, поисковые возможности не масштабируются PostgreSQL.
- **Notifications:** backlog и пики влияют на заказ либо нужен независимый release cadence ≥3 команд.
- **Kafka:** outbox/упрощённая очередь не обеспечивает проверенные throughput/retention/replay, а не потому что Kafka «enterprise».
- **Kubernetes:** ≥5 независимых deployables, ≥2 platform FTE и доказанная экономия после учёта control plane/on-call.

## Что сохраняется на всём пути

Country cells, data contracts, idempotency, outbox/inbox, financial ledger, canonical statuses, OpenTelemetry и CI/CD. Именно эти инвестиции MVP исключают rewrite. Изменяются только физические границы развёртывания и владельцы данных после доказательства.

## Assumptions

- Численные пороги являются стартовыми и пересматриваются Architecture Review по фактической нагрузке и стоимости.
- M12 не обязывает иметь 40–50 сервисов: целевой результат измеряется независимостью и SLO, а не количеством deployment units.
