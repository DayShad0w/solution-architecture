# SLO уведомлений

**Назначение:** доставить разрешённые транзакционные сообщения, не задерживая заказ и не превращая маркетинг в транзакционный трафик.

## SLI

| SLI | Формула / источник | Правила |
| --- | --- | --- |
| Enqueue availability | `1 − (own 5xx + durable enqueue failures) / valid notification requests` | Отказ не должен откатывать уже подтверждённый заказ |
| Dispatch latency | `provider_accepted_at − event_committed_at` | Измеряется по каналам и провайдерам |
| End-to-end delivery | `delivered_at − event_committed_at` | Отдельно от dispatch; offline handset не является отказом собственного API |
| Consent correctness | Маркетинговые отправки без действующего доказательства / все отправки | Цель всегда 0; suppression list проверяется перед каждой маркетинговой отправкой |
| Duplicate user messages | Повторная доставка по `event_id + channel + template_version` | Дедупликация не полагается только на провайдера |

## SLO

| Окно / этап | Цель | Error budget / реакция |
| --- | --- | --- |
| Durable enqueue, M2 | **≥99,9%/30 дней** | 43,2 мин; заказ не затрагивается |
| Dispatch к провайдеру при его штатной работе | 95% ≤60 с; 99% ≤15 мин | Backlog alert и переключение канала |
| Transactional delivery observed | 95% ≤5 мин; 99% ≤30 мин | Измеряется отдельно по SMS/WhatsApp и стране |
| Consent/suppression | 100% маркетинговых отправок имеют основание; отзыв ≤60 с | Немедленная остановка кампании |
| Duplicate user-visible messages | <0,1%; финансовые квитанции разбираются при любом дубле | Template/provider reconciliation |

```yaml
apiVersion: openslo/v1
kind: SLO
metadata:
  name: notifications-enqueue
spec:
  service: notifications
  budgetingMethod: Occurrences
  objectives:
    - target: 0.999
      timeWindow: {duration: 30d, isRolling: true}
  indicator:
    spec:
      ratioMetric:
        good: {metricSource: {type: Prometheus, query: notifications_durable_enqueue_total}}
        total: {metricSource: {type: Prometheus, query: notifications_valid_requests_total}}
```

## SLA перед бизнесом

Гарантируется **не ниже 99,5% monthly durable enqueue** и отсутствие влияния уведомлений на checkout. Доставка на выключенное или offline-устройство не гарантируется. При нарушении маркетинговой политики вся кампания останавливается независимо от availability; транзакционные messages продолжаются через разрешённые шаблоны.

## Assumptions

- Провайдер возвращает accepted/delivered/failed с исходным message ID; если delivered недоступен, SLI честно ограничивается provider acceptance.
- Два SMS на заказ в TCO — оценка; реальные каскады сообщений ограничиваются бюджетом и пользовательскими настройками.
