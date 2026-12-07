# UrbanFlow Documentation Index

Документация разделена по ответственности. Master Plan определяет только roadmap; подробные
требования находятся в профильных документах; Project Status хранит только подтверждённое
фактическое состояние. Исторические версии не являются источником текущих требований.

## Порядок чтения

1. [Master Plan v1.7](docs/urbanflow-data-platform-master-plan-v1.7.md) — исходная точка,
   профессиональная цель, релизы, зависимости, сроки и портфельные точки выхода.
2. [Product Requirements](docs/requirements/product-requirements.md) — бизнес-цель, пользователи,
   обязательный, необязательный и исключённый scope.
3. [Source Catalog](docs/data/source-catalog.md) — проверенные и кандидатные внешние наборы,
   внутренние технические входы, ограничения и правила подключения.
4. [Data Product Catalog](docs/data/data-product-catalog.md) — канонические данные, витрины,
   ML-ready и AI-ready products, бизнес-прогнозы и правила контрактов.
5. [Architecture Overview v0.2](docs/architecture/urbanflow-architecture-overview-v0.2.md) —
   архитектурные принципы, целевая схема и ответственность компонентов.
6. [Non-functional Requirements](docs/requirements/non-functional-requirements.md) — корректность,
   SLO, временная семантика, runtime-профили, безопасность и ресурсные бюджеты.
7. [Learning Plan](docs/learning/learning-plan.md) — исходный профиль, диагностика, компетенции,
   этапы обучения, эксперименты и вопросы защиты.
8. [Benchmark and Evaluation Protocol](docs/quality/benchmark-and-evaluation.md) — правила
   воспроизводимых технических, ML-, LLM- и agent-измерений.
9. [Delivery and Acceptance Plan](docs/delivery/delivery-and-acceptance-plan.md) — структура
   артефактов, первый спринт и Definition of Done релизов.
10. [Project Status](docs/project-status.md) — выполненные, частичные и ожидающие задачи,
    доказательства и текущий рабочий фокус.

## Обзор и рабочие артефакты

- [README](README.md) — краткий обзор, локальная разработка и навигация.
- [ADR template](docs/adr/0000-template.md) — шаблон решения, альтернатив, последствий и проверки.
- [ADR-0001: Trip identity](docs/adr/0001-trip-identity.md) — принятая модель
  `source_record_id`, `event_id` и диагностического `business_fingerprint` для NYC TLC Yellow
  Taxi.
- [Machine profile](docs/benchmarks/machine-profile-template.md) — паспорт контрольной машины для
  воспроизводимых измерений и будущих workload budgets.
- [Source manifests](docs/data/manifests/README.md) — зафиксированные snapshots NYC TLC,
  checksums, schema fingerprints и команды их пересчёта.
- [Reproducible source samples](docs/data/samples/README.md) — правила выборки, генератор и
  проверяемые метаданные локальных samples.
- [Profiling Yellow Taxi](docs/data/profiling/nyc_tlc_yellow_trip_2024-01.md) — подтверждённые
  метрики полного snapshot; [машинный JSON](docs/data/profiling/nyc_tlc_yellow_trip_2024-01.json)
  и команда воспроизводимого запуска находятся рядом с отчётом и в local development runbook.
- [Canonical Trip Schema v0.1](contracts/canonical-trip-schema-v0.1.md) — draft канонической
  схемы `trip_facts`, mapping полей и правила качества данных для Yellow Taxi snapshot 2024-01.
- [Local development runbook](docs/runbooks/local-development.md) — подготовка Python-окружения,
  загрузка и проверка исходных данных, локальная PostgreSQL-база для SQL-практики, команды
  запуска и границы реализованного сценария.
- [SQL practice](sql/exercises/01-sql-basics.md) — учебные SQL-задания Stage 0 и версионированные
  файлы схемы и таблиц локальной базы `urbanflow_learning`.

Новые ADR, contracts, benchmark reports, manifests и runbooks добавляются только по мере
появления соответствующего решения или этапа и затем связываются с профильным документом и
Project Status.

## Исторические документы

- [Master Plan v1.6](docs/urbanflow-data-platform-master-plan-v1.6.md) — последняя монолитная
  версия; заменена v1.7 и набором профильных документов.
- [Master Plan v1.5](docs/urbanflow-data-platform-master-plan-v1.5.md) — заменена v1.6;
  добавила minimum production foundation и каталог публичных бизнес-прогнозов.
- [Master Plan v1.4](docs/urbanflow-data-platform-master-plan-v1.4.md) — заменена v1.5;
  добавила обязательные Applied LLM и AI Agent Engineering этапы.
- [Master Plan v1.3](docs/urbanflow-data-platform-master-plan-v1.3.md) — заменена v1.4.
- [Master Plan v1.2](docs/urbanflow-data-platform-master-plan-v1.2.md) — ранняя историческая версия.
- [Architecture Overview v0.1](docs/architecture/urbanflow-architecture-overview-v0.1.md) —
  монолитный архитектурный baseline; заменён разделённой версией v0.2.

Исторические документы сохранены для прослеживаемости. При конфликте используются текущий код и
проверяемые артефакты для фактического поведения, профильный документ для требований своей
области, Master Plan v1.7 для порядка и Project Status для состояния выполнения.
