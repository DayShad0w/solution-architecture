# Task 3 — НФТ и доступность

| Файл | Назначение |
| --- | --- |
| [nfr-registry.md](nfr-registry.md) | Измеримые НФТ и способы проверки |
| [slo/catalog.md](slo/catalog.md) | SLI/SLO/SLA каталога |
| [slo/payments.md](slo/payments.md) | SLI/SLO/SLA платежей и финансовые инварианты |
| [slo/notifications.md](slo/notifications.md) | SLI/SLO/SLA уведомлений |
| [quality-attribute-scenarios.md](quality-attribute-scenarios.md) | Восемь шестиполевых QAS |
| [fmea.md](fmea.md) | Двенадцать отказов собственных и партнёрских компонентов |
| [availability-strategy.md](availability-strategy.md) | Экономика девяток, staged SLO, RTO/RPO и деградация |
| [adr-002-caching-strategy.md](adr-002-caching-strategy.md) | ADR-002: многоуровневый кеш без потери финансовой истины |
| [observability.md](observability.md) | Четыре золотых сигнала, инструменты, алерты и связь со SLI |
| [diagrams/observability.puml](diagrams/observability.puml) / [PNG](diagrams/observability.png) | Схема сбора телеметрии |

**Принцип:** надёжность измеряется на границе пользовательского сценария, но финансовая корректность не усредняется в доступность. Один двойной charge или потерянный accepted webhook — отдельный критический инцидент, даже при выполненном проценте успешных запросов.
