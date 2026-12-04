# Задание 3. Целевая архитектура данных и аналитическая платформа

Целевое состояние на 12 месяцев сочетает профильные OLTP-системы, централизованный MDM, событийную интеграцию, корпоративный DWH и Lakehouse. Доменные data products используют общую платформу и стандарты; полный Data Mesh не внедряется.

## Артефакты

| Файл | Результат |
| --- | --- |
| [target-data-architecture.md](target-data-architecture.md) | To-Be, компоненты, границы OLTP/OLAP, надёжность и безопасность |
| [architecture-options.md](architecture-options.md) | Сравнение PostgreSQL DWH, Lakehouse, Data Mesh и выбор гибрида |
| [dwh-lakehouse.md](dwh-lakehouse.md) | Распределение данных, роль Iceberg/Trino и ограничения |
| [data-pipelines.md](data-pipelines.md) | Шесть пайплайнов, включая промежуточный PostgreSQL DWH и два big-data-сценария |
| [analytical-model.md](analytical-model.md) | Звезда `fact_transactions`, измерения, итоги и правила сверки |
| [data-products.md](data-products.md) | Пять доменных продуктов с владельцами, потребителями и контрактами |
| [diagrams/target-data-architecture.puml](diagrams/target-data-architecture.puml) | Исходник To-Be |
| [diagrams/target-data-architecture.png](diagrams/target-data-architecture.png) | Рендер To-Be |
| [diagrams/analytical-star-schema.puml](diagrams/analytical-star-schema.puml) | Исходник аналитической звезды |
| [diagrams/analytical-star-schema.png](diagrams/analytical-star-schema.png) | Рендер звезды |

## Итоговый выбор

- **DWH** — обязательный источник согласованных регламентированных и управленческих витрин.
- **Lakehouse (S3-compatible object storage + Apache Iceberg + Trino)** — история, события, исследовательская аналитика и воспроизводимая обработка больших наборов.
- **Kafka** — событийный транспорт с replay; не система записи и не гарантия однократного бизнес-эффекта без идемпотентности.
- **Airflow + dbt** — оркестрация batch и версионированные SQL-трансформации; streaming-консьюмеры работают вне Airflow, но их задания контроля и загрузки могут оркестрироваться им.
- **DataHub** — каталог, владельцы, классификация и lineage от источника до витрины/data product.
- **Data Mesh** применяется на уровне ответственности и публикуемых доменных наборов, а не как разрозненные платформы у каждого направления.
