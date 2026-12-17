# Task 4 — данные и размещение

| Файл | Назначение |
| --- | --- |
| [data-residency-map.md](data-residency-map.md) | Категории × страны, основания, согласия и трансграничная процедура |
| [cloud-regions-comparison.md](cloud-regions-comparison.md) | AWS/GCP/Azure ЮАР и локальные нигерийский/кенийский варианты |
| [adr-003-data-residency.md](adr-003-data-residency.md) | ADR-003 с явной обратимостью |
| [diagrams/c4-container.puml](diagrams/c4-container.puml) / [PNG](diagrams/c4-container.png) | Логические контейнеры по страновым регионам |
| [diagrams/deployment-diagram.puml](diagrams/deployment-diagram.puml) / [PNG](diagrams/deployment-diagram.png) | Площадки, HA, DR и границы данных |
| [failover-plan.md](failover-plan.md) | Решения, шаги, RTO/RPO, потери и failback |

**Решение:** идентифицируемые операционные данные, ключи и backup остаются в стране источника. Публичный каталог может использовать CDN; псевдонимизированные заказы не считаются анонимными. После юридического заключения меняются политики и конфигурация, а не переписывается приложение.
