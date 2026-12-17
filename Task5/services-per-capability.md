# Сервисы по capability

| Capability | Продукт / сервис MVP | Владелец | Внешняя зависимость и контракт |
| --- | --- | --- | --- |
| Product Discovery | PWA + Catalog module + PostgreSQL/Valkey/CDN | Frontend + Catalog owner | CDN только для публичных данных; product/version schema |
| Localized Experience | Locale packs + deep-link router | Product + Localisation partner | Локальный reviewer; App Links/Asset Links |
| Identity & Consent | Keycloak/OIDC + Consent module + suppression registry | Security + DPO | SMS OTP и BSP; назначение/время/источник согласия |
| Order & Stock | Order module + conditional reservation + idempotency registry | Order owner | Нет внешней зависимости на критическом commit |
| Payment Acceptance | Payment adapter + hosted checkout + ledger/inbox/outbox | Payment owner + CFO | Flutterwave NG, Paystack M-Pesa KE, Paystack fallback NG |
| Seller Onboarding | Seller module + WhatsApp flow + KYC back office | Seller Operations + DPO | WhatsApp BSP; KYC vendor при отдельном договоре |
| Delivery | Logistics adapter + canonical shipment state | Logistics owner | Sendbox NG / Sendy KE; REST + webhook + reconciliation |
| Notifications | Notification module + outbox/DLQ + templates | Notification owner + DPO | SMS gateway / WhatsApp BSP; consent and delivery callbacks |
| Flash Sales | Promotion rules + expiring stock reservation | Commercial + Order owner | Нет; время сервера и versioned price обязательны |
| Back Office | Admin UI + RBAC/MFA + audit | Operations + Security | Нет прямого SQL для операторов |
| Executive Analytics | Outbox read model + Metabase | Data owner + CEO | Нет запросов к primary; единый словарь GMV/заказа |
| Platform & Portability | OCI + IaC + CI/CD + OTel + S3-compatible storage | CTO + SRE | Локальные IaaS/colo и сертифицированная K8s distribution после триггера |
| Returns (M6) | Return state machine + PSP refund adapter | Support + CFO | PSP refund status и логистическое подтверждение |
| Seller Analytics (M6) | Seller read model + row-level authorization | Seller Product + Data owner | Только собственные продажи продавца |
| USSD (M6) | USSD session adapter + Order/Status API | Channels + Product | SMS/USSD aggregator; timeout/idempotency |
| B2B (M12) | Pricing/quotes/invoice module | B2B Product + CFO | Бухгалтерская/налоговая интеграция после RFP |
| Video / ML | Отсутствует в базовой архитектуре | DPO + Risk | Отдельный ADR, данные, DPIA и модельный контур |

## Правила взаимодействия

- Модуль владеет своей сущностью; consumer получает API/event/read model, а не чужие credentials.
- Партнёрский ID хранится вместе с internal ID и idempotency key; статус `UNKNOWN` допустим до сверки.
- Каждая внешняя зависимость имеет contract test, timeout, retry policy, DLQ/очередь, владельца и финансовый/операционный fallback.

## Assumptions

- Keycloak, Metabase и OTel — предлагаемые классы OSS, окончательные версии закрепляются после security review.
- Разделение на модули не означает отдельные микросервисы в MVP; выделение следует ADR-001.
