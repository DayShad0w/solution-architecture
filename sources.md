# Внешние источники и границы их использования

Публичные страницы фактически проверены **15.12.2026**. Хронология ADR воспроизводит августовский кейс; значения поэтому используются как актуальный референс, а не как утверждение о ретроспективной оферте. Перед реальной закупкой необходимо повторно получить условия и дату. Внутренние факты A1–A8 перечислены в [реестре](Task1/source-register.md).

## CNCF и переносимость

| Источник | Что подтверждает |
| --- | --- |
| [CNCF Certified Kubernetes Conformance](https://www.cncf.io/certification/software-conformance/) | Программа проверяет совместимость Kubernetes-дистрибутивов и платформ, а не произвольные cloud-native приложения |
| [CNCF Training & Certification](https://www.cncf.io/certification/) | Персональные сертификаты подтверждают компетенции специалистов; они не являются сертификатом Africa Delivery |

## Платёжные провайдеры

| Источник | Публичные значения, использованные в ADR-004 |
| --- | --- |
| [Flutterwave Nigeria — Pricing](https://flutterwave.com/ng/pricing) | Local 2,0%; international 4,8%; transfers NGN 10/25/50 по диапазону |
| [Flutterwave Kenya — Pricing](https://flutterwave.com/ke/pricing) | Local cards 3,2%; wallets & mobile money 2,9%; international 4,8%; transfers KES 100 |
| [Paystack — Pricing](https://paystack.com/pricing) | Nigeria local 1,5% + NGN 100, cap NGN 2 000; international 3,9% + NGN 100; NGN 100 waived under NGN 2 500 |
| [Paystack Kenya — Pricing](https://paystack.com/ke/pricing) | M-Pesa 1,5%; cards 2,9%; international cards 3,8%; volume discounts по запросу; settlement и transfer fees проверяются договором |

**Ограничение:** публичная collection fee не доказывает all-in ≤2,5% и право собирать средства для продавцов. Выплаты, FX, refunds, chargebacks, налоги, settlement и роль маркетплейса фиксируются в оферте. Никакие volume discounts не заложены заранее.

## Регионы и SLA

| Источник | Что подтверждает |
| --- | --- |
| [AWS Global Infrastructure](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/) | Региональная модель и набор базовых сервисов |
| [Amazon RDS Regions](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.RegionsAndAvailabilityZones.html) | Наличие `af-south-1` и независимость регионов; межрегиональная репликация не возникает сама |
| [Amazon EC2 SLA](https://aws.amazon.com/compute/sla/) | Region-level 99,99% при размещении в двух и более AZ; single instance 99,5% |
| [Amazon RDS SLA](https://aws.amazon.com/rds/sla/) | Multi-AZ DB Instance/Cluster 99,95%; single DB 99,5%; компенсация — service credits, не потери бизнеса |
| [Google Cloud Locations](https://cloud.google.com/about/locations) | Глобальные регионы и региональная доступность сервисов |
| [Google Compute Engine SLA](https://cloud.google.com/compute/sla) | Premium Tier multi-zone 99,99%; single instance и Standard Tier имеют другие условия |
| [Cloud SQL SLA](https://cloud.google.com/sql/sla) | Enterprise HA 99,95%; Enterprise Plus HA/read pool с условиями 99,99% |
| [Azure Regions List](https://learn.microsoft.com/en-us/azure/reliability/regions-list) | `southafricanorth` в Johannesburg имеет 3 AZ; paired `southafricawest` в Cape Town |
| [Azure VM Reliability](https://learn.microsoft.com/en-us/azure/reliability/reliability-virtual-machines) | Доступность приложения требует собственной multi-zone архитектуры; повышенный SLA зависит от deployment |

**Ограничение:** SLA конкретного ресурса не равен SLO сквозного пользовательского сценария и не компенсирует GMV. Цены и RTT в Task4 — архитектурные диапазоны до RFP/probes, не значения этих страниц.

## Правовой контекст

| Источник | Что используется |
| --- | --- |
| [South Africa — Protection of Personal Information Act](https://www.gov.za/documents/protection-personal-information-act) | Официальный контекст POPIA: условия обработки, права субъектов, unsolicited electronic communications и трансграничный поток |
| [Нигерийская Nigeria Data Protection Commission](https://ndpc.gov.ng/) | Официальный источник регулятора для последующего подтверждения регистрации и актуальных требований |
| [Kenya Office of the Data Protection Commissioner](https://www.odpc.go.ke/) | Официальный источник для последующей проверки регистрации и руководств |

Предварительное A3 остаётся основным ограничением кейса. Эти ссылки не превращают архитектурный документ в юридическое заключение и не подтверждают универсальную локализацию всех данных; решения принимает локальный юрист/DPO по конкретной цели и потоку.
