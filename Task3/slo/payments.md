# SLO платежей

**Назначение:** принять и восстановить финансовый статус без повторного списания. `UNKNOWN` — допустимый промежуточный статус, а не отказ и не успешная оплата.

## SLI

| SLI | Формула / источник | Правила |
| --- | --- | --- |
| Payment API availability | `1 − (own 5xx + own timeouts + invalid state) / valid charge/status requests` | Время ожидания пользователем M-Pesa PIN и внешний provider outage показываются отдельно |
| Durable acceptance | `durable payment_intents / valid accepted requests` | ACK отправляется только после commit intent + outbox |
| Webhook completeness | `processed_or_reconcilable(provider_event_id) / accepted(provider_event_id)` | ACK провайдеру только после durable inbox; дубликат не считается новым событием |
| Duplicate effects | Число повторных charge/payout/refund по одному business key | Любое значение >0 — SEV1, не усредняется |
| Reconciliation age | `resolved_at − first_unknown_at` | Статус выясняется через webhook/verify с тем же idempotency key |
| Correctness | `Σ internal ledger = Σ PSP confirmed`, сумма/валюта/order | Ноль необъяснимых финансовых расхождений |

## SLO

| Окно / этап | Цель | Error budget / реакция |
| --- | --- | --- |
| Own API availability, M2 | **≥99,9%/30 дней** | 43,2 мин; fast burn останавливает релиз |
| Own API availability, M12 | **≥99,95%/30 дней** | 21,6 мин; 99,99% — отдельный mission-critical gate |
| Durable acceptance | **100%** | Любой ACK без commit — SEV1 |
| Accepted webhooks | **100% processed/reconcilable** | Ручной backlog до нуля перед закрытием инцидента |
| Duplicate charge/payout/refund | **0** | Немедленная остановка затронутого flow и финансовая сверка |
| `UNKNOWN` resolution | p99 ≤15 мин; 0 старше 60 мин без owner | Аварийная ручная очередь |
| Financial reconciliation | 100% PSP settlement batches сверены к следующему рабочему дню | Несверенные суммы не выплачиваются |

```yaml
apiVersion: openslo/v1
kind: SLO
metadata:
  name: payments-api-availability
spec:
  service: payments
  budgetingMethod: Occurrences
  objectives:
    - target: 0.999
      timeWindow: {duration: 30d, isRolling: true}
  indicator:
    spec:
      ratioMetric:
        good: {metricSource: {type: Prometheus, query: payment_good_requests_total}}
        total: {metricSource: {type: Prometheus, query: payment_valid_requests_total}}
```

## SLA перед бизнесом

Платформа гарантирует бизнесу **не ниже 99,5% monthly own payment API** на MVP и обработку всех принятых финансовых событий. Доступность PSP не переупаковывается в собственный SLA. Если основной PSP недоступен, UI предлагает только разрешённый в стране fallback либо просит повторить позже; заказ не помечается оплаченным.

Same-day payout относится только к подтверждённым условиям договора и доставки. При превышении error budget новые payout правила замораживаются; сохранение журналов и сверка продолжаются.

## Assumptions

- Провайдер предоставляет verify/webhook и идемпотентный retry; это проверяется contract test до production credentials.
- Таймауты и retry thresholds калибруются по sandbox/production telemetry, а не по среднему времени ответа.
