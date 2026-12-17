# SLO каталога

**Назначение:** покупатель получает актуальную карточку и список товаров даже при сбое части платформы. Публичный каталог не содержит персональных данных.

## SLI

| SLI | Формула / источник | Правила |
| --- | --- | --- |
| Availability | `1 − (edge 5xx + edge timeouts + invalid responses) / valid GET/HEAD` | Edge и независимая synthetic probe; берётся min двух измерений. Корректные клиентские 4xx исключены, ошибочные собственные 4xx разбираются |
| Freshness | `now − source_published_at` и `now − cache_stored_at` | Ответ с cache age >5 мин без явного `stale` не считается good |
| Latency | `histogram_quantile` server + LCP внешнего устройства | Нельзя усреднять 3G и Wi-Fi в один показатель |
| Correctness | Schema, price version и SKU validation | Невалидный JSON/цена из другой версии = error, даже при HTTP 200 |

## SLO

| Окно / этап | Цель | Error budget |
| --- | --- | --- |
| Availability, M2, rolling 30 дней | **≥99,9%** | 43,2 мин/30 дней |
| Availability, M12 после HA gate | **≥99,99%** | 4,32 мин/30 дней |
| Freshness публичного каталога | 99% ответов ≤60 с; stale-if-error ≤5 мин | Превышение расходует availability budget |
| Server latency при 100 RPS | p99 ≤500 мс cached; ≤900 мс miss | Отдельный latency burn alert |
| Пользовательский first product на целевом 3G | p99 ≤2 с; initial payload ≤350 КБ | Обязательный release gate |
| Throughput | 200 RPS 60 мин, errors <0,1%, CPU/DB <70% | Перед launch и ежеквартально |

```yaml
apiVersion: openslo/v1
kind: SLO
metadata:
  name: catalog-availability
spec:
  service: catalog
  budgetingMethod: Occurrences
  objectives:
    - target: 0.999
      timeSliceTarget: 0.999
      timeWindow: {duration: 30d, isRolling: true}
  indicator:
    spec:
      ratioMetric:
        good: {metricSource: {type: Prometheus, query: catalog_good_requests_total}}
        total: {metricSource: {type: Prometheus, query: catalog_valid_requests_total}}
```

## SLA перед бизнесом

На MVP бизнесу гарантируется **не ниже 99,5% monthly** для публичного чтения, если нет утверждённого иного договора. Внутренний SLO выше SLA и создаёт запас. Внешняя мобильная сеть и устройство не входят в платформенный SLA, но измеряются как пользовательский опыт.

При нарушении: SEO/marketing traffic временно ограничивается, сохраняется stale read-only, выполняется incident review до следующей рекламной волны. При fast burn — блокируются необязательные релизы. Денежные service credits не обещаются без отдельного коммерческого договора.

## Assumptions

- Целевой 3G-профиль и набор low-end Android утверждаются с маркетингом до W5; серверный p99 не подменяет LCP.
- Второй контур и 99,99% включаются после успешного failover и решения CFO/инвестора.
