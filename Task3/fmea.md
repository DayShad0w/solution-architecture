# Failure Mode and Effects Analysis (FMEA)

- **Система:** Africa Delivery MVP и партнёрские интеграции
- **Дата:** 2026-08-21
- **Владелец:** CTO / SRE; финансовые инварианты — CFO
- **Шкалы:** Severity, Occurrence, Detection — 1…10; у D большое значение означает позднее обнаружение. **RPN = S × O × D.**
- **Порог:** RPN ≥100 требует митигации до go-live; S=10 всегда критичен независимо от RPN. Остаточный RPN рассчитан только как цель после выполнения действия, а не как достигнутый факт.

| ID | Компонент / шаг | Потенциальный отказ | Эффект | S | Причина | O | Базовые controls | D | RPN | Рекомендуемое действие / паттерн | Владелец | Остаточный RPN | Статус |
| --- | --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: | --- | --- | ---: | --- |
| FM-01 | PostgreSQL primary | Недоступность или повреждение primary | Checkout останавливается; риск потери заказов | 10 | Узел/AZ, I/O, ошибка миграции | 4 | Backup и health check | 3 | 120 | Синхронная HA реплика, PITR, restore test, migration gate, read-only catalog | SRE + DBA | 40 | К запуску |
| FM-02 | Локальный ЦОД | Потеря всей площадки | Длительный простой страновой ячейки | 10 | Энергия, сеть, стихия | 3 | Внешний мониторинг | 2 | 60 | Вторая площадка в стране, async replica, IaC rebuild, DR game day; трансграничный failover запрещён без legal gate | CTO + юрист | 40 | M6 gate |
| FM-03 | PSP charge | Timeout после списания; повтор запроса | Двойное списание или ложный unpaid | 10 | Сеть, зависание PSP, retry | 6 | Только HTTP timeout | 5 | 300 | Idempotency key, `UNKNOWN`, durable inbox/outbox, verify/reconciliation, **0 blind retry** | Payment owner + CFO | 40 | К запуску |
| FM-04 | PSP webhook | Потеря, дубль или подделка события | Неверный статус заказа/выплаты | 10 | Повторная доставка, replay, сбой consumer | 5 | Signature secret | 5 | 250 | Verify signature, durable inbox до ACK, unique provider_event_id, replay-safe consumer, status query | Payment owner | 40 | К запуску |
| FM-05 | Sendbox/Sendy | API недоступен или меняет контракт | Отправление не создано; заказ оплачен | 7 | Партнёр, сеть, версия API | 6 | Request timeout | 4 | 168 | ACL, contract tests, Circuit Breaker, Retry с backoff (bounded, только для query) для query, очередь создания, ручной fallback и сверка | Logistics owner | 56 | К запуску |
| FM-06 | SMS/WhatsApp BSP | Throttling или outage | Нет OTP/статуса; повторная нагрузка | 6 | Лимиты, шаблон, провайдер | 7 | Базовый retry | 3 | 126 | Exponential backoff + jitter, quota/Bulkhead, Circuit Breaker, альтернативный разрешённый канал, DLQ | Notification owner | 36 | К запуску |
| FM-07 | Outbox worker | События накапливаются или читаются повторно | Задержка SMS/аналитики/логистики | 7 | Worker down, poison event, lock expiry | 4 | Worker logs | 5 | 140 | At-least-once, idempotent consumer, DLQ, lag/age alerts, replay и poison-event runbook | Backend + SRE | 42 | К запуску |
| FM-08 | Flash-sale inventory | Конкурентный oversell | Возвраты, жалобы, финансовые потери | 9 | Race condition, cache stock | 5 | UI stock | 5 | 225 | Не кешировать stock как истину; conditional DB update/short reservation с expiry; одна запись резерва; rate limit | Order owner | 36 | К запуску |
| FM-09 | Valkey / CDN | Устаревшие цена/контент или недоступность | Расхождение цены, ошибка чтения | 6 | Пропущенное событие, TTL, node loss | 5 | TTL | 4 | 120 | Versioned keys, outbox invalidation, cache-aside fallback, checkout revalidate, stale-if-error только каталог | Catalog owner | 48 | К запуску |
| FM-10 | Object storage | Потеря изображений/backup | Пустой каталог; невозможность restore | 7 | Удаление, отказ storage | 3 | Versioning | 4 | 84 | Versioning + retention, отдельные credentials, in-country replica, checksum/restore drill | SRE | 42 | К запуску |
| FM-11 | Ключи и секреты | Утечка или потеря KMS/Vault key | Компрометация либо необратимая потеря данных | 10 | Нарушение доступа, ошибка ротации | 2 | RBAC и encryption | 6 | 120 | Envelope encryption, split duties, in-country backup keys, rotation/restore test, revoke runbook, нет секретов в CI logs | Security + DPO | 20 | К запуску |
| FM-12 | PWA / мобильная сеть | Обрыв связи и повторный submit | Дубли заказа, потерянная корзина | 7 | 3G/LTE, low-end device | 8 | Browser storage | 3 | 168 | Persistent cart, client request ID, idempotent API, explicit sync status, малые bundles и resume test | Frontend + Order | 56 | К запуску |

## Ритуал пересмотра

Еженедельно до запуска владельцы закрывают доказательства по FM-01/03/04/05/06/07/08/11/12. После инцидента оценки O и D пересматриваются по фактическому обнаружению, а не оставляются постоянными. Любое действие со статусом «К запуску» без evidence блокирует соответствующий flow или запуск.

## Assumptions

- Оценки S/O/D — экспертный приоритет проектирования до появления эксплуатационной статистики.
- Вероятность отказов партнёров не выдумывается как SLA; она заменяется измеренными incident/status данными после запуска.
