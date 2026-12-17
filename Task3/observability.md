# Наблюдаемость

![Схема сбора телеметрии](diagrams/observability.png)

## Архитектура сбора

OpenTelemetry SDK встроен в Go API/workers и PWA только для обезличенных RUM-событий. Каждый запрос получает `trace_id`, `correlation_id`, `country`, `service`, `module`, `version`; `order_id` и `payment_intent_id` — случайные идентификаторы без MSISDN, имени, адреса или PAN. Country-local OTel Collector выполняет redaction, tail sampling и маршрутизацию.

| Сигнал | Инструмент | Хранение и доступ |
| --- | --- | --- |
| Metrics | Prometheus + recording rules | Country-local TSDB; 15 месяцев агрегированных метрик без ПДн |
| Logs | Structured JSON → Loki | 30 дней hot; allowlist полей, DLP, RBAC и audit |
| Traces | OTel → Tempo | 7 дней; 100% errors/payment traces, 10% обычных, tail sampling |
| Dashboards/alerts | Grafana + Alertmanager | Разделённые technical, SLO и business views; on-call integration |
| External probes | Blackbox/synthetic без реальных ПДн | Независимый замер catalog/payment sandbox; никаких боевых списаний |
| Business events | Outbox → read model | Сверка заказов/платежей, а не только инфраструктурные счётчики |

## Четыре золотых сигнала

| Сервис | Latency | Traffic | Errors | Saturation |
| --- | --- | --- | --- | --- |
| Catalog | p50/p95/p99 server + LCP; cache age | RPS по SKU/locale, bytes | 5xx, invalid schema, stale >5 мин | CPU/memory, DB connections, cache hit/miss, DB read CPU |
| Payments | Own charge/status p99; `UNKNOWN` age | Intents, verify, webhooks, payout | Own 5xx, signature fail, duplicates, reconciliation delta | PSP pool/queue, outbox lag, DB locks, PSP timeout rate |
| Notifications | Enqueue and dispatch p95/p99 | Events/channel/country | Provider failure, DLQ, duplicates, consent block | Backlog age/count, rate quota, worker pool |
| Order/Logistics | Accept and partner call p99 | Orders, shipment requests | State mismatch, rejected shipment | Inventory locks, partner circuit state, retry/DLQ |

## Связь метрик со SLI

- **Availability:** recording rules считают good/total на edge; synthetic success выступает независимым вторым SLI. В alert идёт худшее значение, не среднее.
- **Latency:** histogram buckets определены заранее; нельзя считать p99 из усреднённых per-instance процентилей. Внешний RUM хранится отдельно от server SLI.
- **Долговечность:** `accepted = durable inbox = processed + reconcilable backlog`; `UNKNOWN` старше 15 мин имеет собственный alert. Финансовая сверка не заменяется Prometheus.
- **Деградация:** метрика `stale_response` не скрывается как success без метки; backlog notifications не учитывается как payment downtime, но виден на единой trace.

## Алерты и реакция

| Условие | Канал | Первое действие / runbook |
| --- | --- | --- |
| 2% месячного error budget за 1 ч или 10% за 6 ч | Page primary + secondary | Freeze release, включить dependency graph и SLO dashboard |
| Любой duplicate charge/payout/refund | SEV1, CFO + Payment owner | Остановить затронутый flow, сохранить доказательства, начать сверку |
| `UNKNOWN` >15 мин или accepted webhook backlog | Payment on-call | Verify с тем же ключом, ручная очередь, нет blind retry |
| Outbox oldest >60 с / DLQ >0 | SRE + владелец модуля | Включить replay/runbook; poison event изолировать |
| Consent send without proof >0 | Немедленная остановка кампании | Suppression audit, юрист/DPO и маркетинг |
| ПДн/PAN обнаружены в логе/egress | Security SEV1 | Блокировать поток, отозвать доступ, выполнить incident procedure |

Алерт содержит владельца, SLI, ссылку на dashboard/runbook, страну и release. Не создаются page на обычный CPU без связи с пользовательским эффектом; saturation анализируется вместе с latency и очередями.

## Доказательства готовности

Каждый critical service имеет SLO, dashboard, два burn-rate alert, владельца и versioned runbook. Game day проверяет обнаружение отказа БД, PSP, логистики, уведомлений и потерю телеметрии. Отключение observability не останавливает checkout; локальный буфер ограничен и имеет backpressure.

## Assumptions

- Инструменты — предлагаемый OSS baseline; хранение и egress настраиваются под итоговую Data Residency Map.
- 100% payment traces подразумевает redaction и ограниченный retention, а не сбор полезной нагрузки платежа.
