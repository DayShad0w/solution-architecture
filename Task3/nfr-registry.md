# Реестр нефункциональных требований

**M2** — запуск, **M12** — целевое состояние. Значения до M12 не выдаются за уже достигнутые характеристики.

| ID | Категория | Требование | Метрика | Целевое значение | Способ проверки | Источник |
| --- | --- | --- | --- | --- | --- | --- |
| NFR-01 | Доступность | Каталог доступен при отказе одного приложения/зоны | Successful valid requests / all valid | M2 ≥99,9%/30 дней; M12 ≥99,99% после gate | Edge + synthetic; отказ узла | A1, A5; C03 |
| NFR-02 | Доступность | Payment API не зависит от notification/logistics | Payment availability; dependency errors | M2 ≥99,9%; M12 ≥99,95%; сбой SMS не влияет на charge | Contract и dependency-off tests | A1, A5 |
| NFR-03 | Деградация | Каталог read-only сохраняется, checkout не имитирует успех | Cache hit, stale age, checkout response | stale-if-error ≤5 мин; заказ не принимается без durable commit | DB/edge outage game day | A1, A2 |
| NFR-04 | Latency | Первый товар на low-end 3G | LCP/p99, bytes первого экрана | p99 ≤2 с; initial payload ≤350 КБ, LQIP ≤30 КБ | WebPageTest + реальные устройства | A2; C07 |
| NFR-05 | Latency | API каталога и checkout | Server histogram p99 | Catalog ≤500 мс cached/≤900 мс miss; order accept ≤1 с без PSP wait | k6 + OTel, внешняя probe | A2 |
| NFR-06 | Throughput | Запас над сценарием запуска | RPS 60 мин, ошибка, saturation | 200 RPS catalog + 40 RPS checkout (2× сценарий), errors <0,1% | Arrival-rate k6; DB/CPU <70% | A5; C02 |
| NFR-07 | Масштаб | Stateless app масштабируется без изменения клиента | Время добавления узла; error rate | ≤10 мин на approved IaaS; нет локальной session state | Scale-out test и rolling deploy | A5 |
| NFR-08 | RTO/RPO | Отказ AZ не теряет подтверждённые деньги | Recovery time; committed tx delta | RTO ≤15 мин; RPO=0 для acknowledged payment/order | Sync HA failover и сверка | A5; C03 |
| NFR-09 | RTO/RPO | Отказ площадки восстанавливается в стране | RTO/RPO; backup restore | M2 RTO ≤60 мин, RPO ≤5 мин; M12 ≤15/≤1 мин | Ежеквартальный regional game day | A3, A5 |
| NFR-10 | Долговечность | Нет двойных денежных эффектов и потери accepted webhooks | Idempotency/reconciliation | 0 duplicates; 0 unexplained accepted−processed; `UNKNOWN` p99 ≤15 мин | Fault injection + ежедневная сверка | A1, A3 |
| NFR-11 | Notification | Провайдер не блокирует заказ | Enqueue latency; delivery lag | Durable enqueue p99 ≤500 мс; 99% accepted events к провайдеру ≤15 мин | Partner outage test и lag | A2 |
| NFR-12 | Низкая связь | Повтор после обрыва безопасен | Duplicate order rate; resume success | 0 дублей по client request ID; корзина сохраняется 30 дней | Offline/2G/3G switching tests | A2 |
| NFR-13 | Переносимость | Компоненты запускаются у другого compute/on-prem | Exit drill duration; proprietary API | План ≤10 рабочих дней после M6; OCI, PostgreSQL, S3-compatible | Ежегодный clean-room deployment | A5; C04 |
| NFR-14 | Cloud native | Декларативная поставка и восстановление | Manual prod changes; rollback | 0 неучтённых изменений; rollback ≤10 мин; health checks 100% | CI/CD audit и rollback test | A5 |
| NFR-15 | Data residency | ПДн/ключи/backup не покидают страну без gate | Egress flows; region policy | 100% запрещённых потоков blocked; 0 ПДн в CDN/внешних логах | IaC policy tests, DLP и firewall audit | A3, A7; C04 |
| NFR-16 | Consent | Маркетинг отправляется только при действующем основании | Sends without proof; suppression lag | 0; отзыв действует ≤60 с для новых отправлений | Consent contract/property tests | A2, A3; C08 |
| NFR-17 | Security | Минимальные привилегии и защита платёжного контура | MFA/RBAC, PAN/CVV, vulnerabilities | 0 PAN/CVV; 100% admins MFA; critical CVE до go-live =0 | DLP, IAM review, SAST/DAST/pentest | A3 |
| NFR-18 | Observability | Критические запросы трассируются без ПДн | Trace/log coverage, redaction | 100% errors + payment traces; 100% critical services со SLI/runbook | OTel trace audit и log scan | A5 |
| NFR-19 | Восстановление | Backup пригоден, а не только создан | Restore success; integrity | Ежемесячный restore; ежеквартальный полный rehearsal; 100% сверка | Automated restore и контрольные суммы | A1, A5 |
| NFR-20 | Maintainability | Модульные границы не разрушаются | Forbidden deps/cross-module SQL | 0 нарушений; один writer на сущность | ArchUnit/dependency CI + DB grants | A5; C02 |
| NFR-21 | Стоимость | Расходы не превышают CFO и измеряются на заказ | Recurring/мес.; cost/order | ≤$5k первые 6 мес.; PSP all-in ≤2,5% GMV | Billing tags, TCO и PSP invoice | A6 |
| NFR-22 | Локализация продукта | Core UI доступен на 5 языках без потери функции | Locale coverage; deep link success | EN/FR/SW/HA/YO core UI 100%; deep link в SKU ≥99% | UI/deep-link matrix и native review | A2; C06 |

## Assumptions

- Нагрузочные величины M2 получены из сценария 20 RPS checkout и 100 RPS catalog с двукратным запасом, не из гарантированного спроса.
- Дополнительные SLO 99,99% применяются только после финансирования и успешных испытаний; внешняя сеть и устройство исключены из внутреннего SLI, но измеряются отдельно.
