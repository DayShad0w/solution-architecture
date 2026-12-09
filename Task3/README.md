# Задание 3. Архитектура AI-сервисов

## Флагман № 1

- [C4 Container](diagrams/flagship-container.puml) — [PNG](diagrams/flagship-container.png).
- [C4 Component](diagrams/flagship-component.puml) — [PNG](diagrams/flagship-component.png).
- [flagship-service-design.md](flagship-service-design.md) — границы, режим, автоматизация, fallback, мониторинг и угрозы T1–T5.
- [prioritization-response.schema.json](contracts/prioritization-response.schema.json) — машиночитаемый выходной контракт.

## Инициатива № 18

- [C4 Container](diagrams/document-extraction-container.puml) — [PNG](diagrams/document-extraction-container.png).
- [document-extraction-design.md](document-extraction-design.md) — обработка документов, доказательный контракт, ручной контур и безопасность.

## Инициатива № 4

- [C4 Container](diagrams/delinquency-forecast-container.puml) — [PNG](diagrams/delinquency-forecast-container.png).
- [delinquency-forecast-design.md](delinquency-forecast-design.md) — пакетный прогноз, публикация, fallback и мониторинг.

## Общие свойства

Во всех трёх решениях модель изолирована адаптером, её выход не является бизнес-командой. Каждый результат версионируется и валидируется до публикации. Недоступность модели возвращает процесс на baseline, а не останавливает работу банка. Границы T* на схемах соответствуют таблицам угроз в документах, а не декоративным рамкам.
