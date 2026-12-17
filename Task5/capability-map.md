# Capability Map и Build/Buy/Partner

Стоимость указана как **человеко-недели (pw)** из уже заложенного ФОТ, где 1 pw ≈$1 000, либо как external run fee. Это распределение существующей модели A, а не дополнительные суммы к TCO.

| L1 | L2 capability | Этап | Решение | Обоснование и стоимость | Главный риск |
| --- | --- | --- | --- | --- | --- |
| Customer Experience | Product Discovery & localized storefront | MVP | **Build** | Каталог/корзина — дифференциация и low-bandwidth опыт; 12 pw ≈$12k | Нестабильный 3G и пять языков |
| Customer Experience | Identity, consent & notification preferences | MVP | **Buy/OSS + Build policy** | Keycloak/OIDC не изобретаем; собственный consent evidence — 8 pw ≈$8k + shared run | Отзыв/локализация и account takeover |
| Commerce | Order, price and stock reservation | MVP | **Build** | Бизнес-инварианты заказа и flash-sale; 12 pw ≈$12k | Oversell и duplicate submit |
| Commerce | Payment acceptance & reconciliation | MVP | **Partner + thin Build adapter** | Лицензия/PSP обязательны; 10 pw ≈$10k; 2,2% GMV planning cap | All-in тариф, timeout и settlement |
| Commerce | Returns & refund workflow | M6 | **Build + Partner** | Правила маркетплейса свои, деньги возвращает PSP; отдельная оценка M6 | Мгновенный refund и fraud |
| Seller | WhatsApp-assisted onboarding & KYC | MVP | **Build workflow + Partner BSP/KYC** | 100 продавцов не требуют полного seller portal; 8 pw ≈$8k + BSP fee | Качество KYC и хранение документов |
| Seller | Seller cabinet & analytics | M6 | **Build + Buy/OSS BI** | Дифференциация после подтверждения продаж; Metabase/BI не изобретаем | Данные других продавцов |
| Fulfilment | Delivery orchestration | MVP | **Partner: Sendbox/Sendy** | Собственный build = 4 инженера × 6 мес. = $96k + $72k/год и не нужен при 100 продавцах; adapter 8 pw | SLA/покрытие и двойные отправления |
| Fulfilment | Track & trace / pickup fraud controls | M6 | **Build status model + Partner data** | Канонический статус независим от двух API; video отдельно после DPIA | Разные статусы и доказательства выдачи |
| Communications | Transactional SMS / WhatsApp | MVP | **Partner** | Нужны местные операторы, шаблоны и доставка; 2 SMS $0,06 + WhatsApp $0,02/заказ | Consent, throttle и стоимость |
| Communications | USSD / SMS assisted order | M6 | **Partner gateway + Build flows** | Полный offline-order после измерения спроса; USSD status раньше | Session timeout и подтверждение заказа |
| Trust | Back office, moderation & disputes | MVP | **Build minimum + Buy/OSS admin** | Обязателен для KYC, контрафакта и ручного fallback; 10 pw ≈$10k | Чрезмерные права и ручная нагрузка |
| Trust | Fraud & pickup video | M6 rules / после legal ML-video | **Buy rules first; video не запускать** | Правила дешевле ML; video требует правового основания, не оправдана по умолчанию | ПДн, ложные блокировки, хранение видео |
| Enterprise | Executive analytics | MVP | **Buy/OSS + Build metrics** | Read model + Metabase, 6 pw ≈$6k; refresh ≤60 с | «Пять разных GMV» и запросы к primary |
| Enterprise | Integration & portability | MVP | **Build thin adapters + Buy/OSS infra** | OCI, PostgreSQL, S3 API, OTel; исключает переписывание партнёров | Скрытая зависимость от API |
| Enterprise | B2B pricing, invoices and credit | M12 | **Build discovery, кредит — Partner/NO-GO** | B2B без собственного кредитного скоринга; отдельный TCO | Дебиторская задолженность и лицензии |
| Growth | Loyalty, recommendations, live commerce | После MVP / M12+ | **Buy/Partner перед Build** | Сначала доказать retention/ROI; live и AI не в critical path | Рекламные обязательства и нулевой спрос |

## Правила выбора

- **Build:** клиентская дифференциация, финансовые инварианты и канонические модели статусов.
- **Buy/OSS:** commodity с проверенным сообществом и exit path; «бесплатный» продукт всё равно получает run/TCO.
- **Partner:** лицензии, физическая сеть и масштаб, который нельзя создать за восемь недель. Партнёр не получает произвольный доступ к country cell.
- **Пересмотр:** изменение unit cost >10%, новый закон, отказ SLA или достижение порогов ADR-001/004.

## Assumptions

- Человеко-недели — распределительные сметы для сравнения, не утверждённый backlog; они не суммируются с ФОТ повторно.
- Тарифы BSP, PSP и логистики — плановые допущения до договора; go-live без подтверждённого all-in ≤2,5% запрещён.
