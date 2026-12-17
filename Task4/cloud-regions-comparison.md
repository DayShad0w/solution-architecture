# Сравнение вариантов размещения

## Методика

**Latency:** ориентировочный RTT Lagos / Nairobi / Johannesburg, диапазон для архитектурного отбора, а не измеренный SLA. До контракта выполняются 7-дневные probes из трёх операторских сетей; p95 и packet loss важнее среднего.

**Цена:** месячная смета reference workload — 2×VM 4 vCPU/16 GB, небольшая HA PostgreSQL, 500 GB object/backup и 1 TB egress, без long-term commitments. Для local/colo часть managed-работы оценивается отдельно; цифры **не коммерческие предложения** и не равны полному recurring $5k.

| Провайдер / регион | Доступные сервисы | RTT Lagos / Nairobi / Johannesburg | Смета $/мес. | SLA и ограничения | Вывод |
| --- | --- | --- | --- | --- | --- |
| **AWS af-south-1, Cape Town** | EC2/ECS/EKS, RDS PostgreSQL, S3, KMS, ELB; CloudFront — глобальный сервис | 140–220 / 180–270 / 20–45 мс | **1 050–1 650** | EC2 multi-AZ 99,99%; RDS Multi-AZ 99,95%; это SLA ресурсов, не приложения | Подходит для ZA и публичных/разрешённых данных; не решает локализацию NG/KE |
| **GCP africa-south1, Johannesburg** | Compute Engine, GKE, Cloud SQL, Cloud Storage, KMS, Load Balancing | 150–230 / 190–280 / 5–30 мс | **1 000–1 700** | Compute Premium multi-zone 99,99%; Cloud SQL Enterprise HA 99,95%, Enterprise Plus HA 99,99% | Сильный ZA-кандидат; близость к Johannesburg лучше для ZA, но не основание экспортировать ПДн |
| **Azure South Africa North, Johannesburg** | VM/VMSS, AKS, Azure Database, Storage, Key Vault, Load Balancer | 150–230 / 190–280 / 5–30 мс | **1 050–1 750** | Регион имеет 3 AZ; повышенный VM SLA требует 2+ VM в 2+ AZ; БД проверяется отдельно | Альтернатива ZA; региональный pairing не означает разрешение трансграничной репликации |
| **Нигерийский local IaaS/colo, 2 площадки NG** | VM/bare metal + OCI; PostgreSQL self-managed/managed по RFP; S3-compatible, LB и KMS/Vault — по каталогу | **5–25** / 120–220 / 180–260 мс | **900–1 800 + DR** | SLA 99,9–99,99% только по контракту; проверить независимость питания/сети, отчётность, invoice 45 дней | **Выбран для NG** — единственный из четырёх классов, обеспечивающий физическую локализацию |
| **Кенийский local IaaS/colo, 2 площадки KE** | Аналогично; M-Pesa connectivity и локальные carriers проверяются | 30–90 / **5–25** / 160–240 мс | **900–1 800 + DR** | Только RFP/договор; регистрация и платёжные требования подтверждает юрист | **Выбран для KE** как консервативный режим до A3-заключения |

## Единые критерии RFP

1. Два действительно независимых failure domain в стране: разные ЦОД, питание, carriers и административный blast radius; две VM в одном ЦОД не засчитываются как DR.
2. Поддержка OCI, PostgreSQL PITR, S3-compatible lifecycle/versioning, private networking, KMS или локальный Vault, OpenTelemetry и инфраструктурного API.
3. Invoice с оплатой 45 дней, без карты, годовой предоплаты и reserved commitments; каждая позиция >$500/мес. идёт к CFO с альтернативой.
4. Договорные RTO/RPO, поддержка 24/7, эскалации, exit/export, удаление при выходе, список субподрядчиков и фактические backup regions.
5. Load test: p95/p99 latency, jitter/loss, payment callbacks и failover из реальных Nigerian/Kenyan mobile networks.

## Решение по регионам

- **Нигерия:** локальная страновая ячейка и вторая площадка в Нигерии; зарубежный cloud только для публичного каталога или после явного legal gate.
- **Кения:** аналогичная локальная ячейка до уточнения требований; GCP/AWS/Azure ЮАР не рассматриваются как автоматический DR.
- **ЮАР:** открытая конкуренция AWS/GCP/Azure после запуска NG/KE. По предварительной задержке Johannesburg имеет преимущество для местных пользователей; окончательный выбор определяется сервисами, измеренной сетью и ценой, а не привычкой к бренду.

## Assumptions

- Цены и диапазоны RTT являются оценками на 2026-08 и должны быть заменены результатами RFP/probes; они не используются как юридическое или финансовое обещание.
- Доступность конкретных сервисов и поколений VM проверяется на дату развёртывания. Источники по регионам и SLA: [sources.md](../sources.md).
