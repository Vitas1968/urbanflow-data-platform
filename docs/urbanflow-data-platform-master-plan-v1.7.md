# UrbanFlow Data Platform — Master Plan

| Параметр | Значение |
|---|---|
| Версия | 1.7 |
| Статус | актуальный roadmap проекта и обучения |
| Дата | 2026-12-02 |
| Горизонт планирования | до одного года при 8–12 часах в неделю |

> **Изменение v1.7:** Master Plan возвращён к роли roadmap. В нём остаются исходная точка,
> профессиональная цель, последовательность этапов, зависимости, сроки, точки выхода и правила
> изменения маршрута. Подробные требования, источники, data products, архитектура, NFR/SLO,
> учебная программа, протоколы измерений и критерии приёмки вынесены в отдельные связанные
> документы. Технический и учебный scope v1.6 не сокращён — изменена структура документации;
> верхнеуровневый roadmap дополнительно показывает цель ML-набора на 12 последовательных месяцев.

Редакция Master Plan (`v1.7`) и версии продукта (`1.0`, `1.5`, `2.0`) — независимые нумерации.

## 1. Назначение и границы

Master Plan отвечает на пять вопросов:

1. от какой профессиональной точки начинается обучение;
2. к каким ролям и портфельным результатам ведёт проект;
3. в какой последовательности проходят этапы и релизы;
4. какие зависимости и временные ограничения определяют маршрут;
5. по каким точкам выхода принимается решение продолжать, публиковать результат или менять темп.

Master Plan не является архитектурной спецификацией, каталогом данных, учебным конспектом,
техническим заданием этапа или backlog. Эти сведения находятся в документах из следующего
раздела. Фактическое выполнение задач определяется только статусом проекта и проверяемыми
артефактами, а не формулировками roadmap.

## 2. Порядок чтения документации

| Порядок | Документ | На какой вопрос отвечает |
|---:|---|---|
| 1 | **Master Plan v1.7** | Куда идём, в каком порядке и за какое время |
| 2 | [Product Requirements](requirements/product-requirements.md) | Что должна дать система и что входит в scope |
| 3 | [Source Catalog](data/source-catalog.md) | Какие внешние наборы проверены или рассматриваются и какие внутренние технические входы разрешены |
| 4 | [Data Product Catalog](data/data-product-catalog.md) | Какие данные, витрины, ML- и AI-ready продукты публикуются |
| 5 | [Architecture Overview v0.2](architecture/urbanflow-architecture-overview-v0.2.md) | Как устроена целевая система и где проходят границы компонентов |
| 6 | [Non-functional Requirements](requirements/non-functional-requirements.md) | Какие свойства корректности, производительности, безопасности и восстановления обязательны |
| 7 | [Learning Plan](learning/learning-plan.md) | Какие компетенции и практические этапы осваиваются |
| 8 | [Benchmark and Evaluation Protocol](quality/benchmark-and-evaluation.md) | Как измеряются технические, ML-, LLM- и agent-результаты |
| 9 | [Delivery and Acceptance Plan](delivery/delivery-and-acceptance-plan.md) | Какие артефакты и проверки закрывают спринт и релизы |
| 10 | [Project Status](project-status.md) | Что фактически выполнено и что делать следующим |

Корневой [индекс документации](../INDEX.md) является навигационной точкой. При конфликте текущий
код и проверяемые артефакты определяют фактическое поведение, специализированный документ —
требования своей области, а Master Plan — порядок и приоритеты движения.

## 3. Исходная точка и профессиональная цель

Подтверждённая исходная точка — пять лет коммерческой Android-разработки. План рассматривает
автора как действующего software engineer и не требует повторного изучения программирования с
нуля. Конкретные переносимые навыки подтверждаются диагностикой; Android-опыт не считается
коммерческим опытом Data Engineering.

Целевая траектория:

```text
опытный Android / Software Engineer
    → Big Data Engineer с ML-ready data platform
    → AI Data / Applied LLM Engineer
    → AI Agent Engineer как последующее расширение
```

Первый обязательный профессиональный рубеж — самостоятельно строить и защищать production-like
batch- и streaming-платформу данных. Следующий рубеж — готовить проверенные данные и knowledge
products для LLM-систем. Агентный слой добавляется только поверх завершённых Data и Grounded LLM
релизов.

Подробная карта перехода, диагностика и компетенции находятся в
[Learning Plan](learning/learning-plan.md).

## 4. Результаты проекта

Проект развивается через три самостоятельных портфельных релиза:

1. **Portfolio Release 1.0 — Big Data Engineering.** Воспроизводимая batch- и streaming-платформа,
   lakehouse, аналитический serving, data quality, observability, ML-ready datasets и batch
   predictions.
2. **Grounded LLM Release 1.5 — AI Data / Applied LLM Engineering.** Provider-neutral model
   adapter, опубликованные знания, retrieval, citations, evaluation и явный отказ при недостатке
   подтверждений.
3. **Agentic Release 2.0 — AI Agent Engineering.** Ограниченный read-only агент с типизированными
   tools, policy enforcement вне модели, limits, traces, human handoff и agent evaluation.

Каждый релиз публикуется и демонстрируется самостоятельно. AI-развитие не задерживает и не
подменяет Release 1.0. Детальный продуктовый scope определён в
[Product Requirements](requirements/product-requirements.md), а критерии приёмки — в
[Delivery and Acceptance Plan](delivery/delivery-and-acceptance-plan.md).

## 5. Дорожная карта

| Этап | Результат | Зависимость | Ориентир при 8–12 ч/неделю |
|---|---|---|---:|
| 0.1 Foundation | Диагностика, Python bridge, требования, profiling, contracts, SQL и ML use case | Нет | 3–4 недели |
| 0.2 Batch MVP | Первый воспроизводимый вертикальный batch-срез, ML-ready sample и один запрос ClickHouse | 0.1 | ещё 5–7 недель |
| 0.5 Reliable Batch | Airflow, DQ gates, backfill, failure recovery, Spark benchmark и point-in-time feature pipeline | 0.2 | ещё 7–9 недель |
| 0.7 Streaming Beta | Kafka replay, Structured Streaming, event time и reconciliation | 0.5 | ещё 5–7 недель |
| 0.9 Lakehouse and Operations | Iceberg, ClickHouse, monitoring, recovery и resource budgets | 0.7 | ещё 7–9 недель |
| 1.0 Portfolio Release | Public-quality Big Data/ML Data Engineering релиз, ML-ready набор с предварительной целью 12 месяцев и benchmark 10/50/100+ млн записей | 0.9 | ещё 3–4 недели |
| AI-1 Applied LLM Foundation | Model adapter, structured outputs и baseline evaluation | 1.0 | входит в резерв Release 1.5 |
| AI-2 Grounded Assistant (Release 1.5) | Knowledge publishing, retrieval, citations, security и LLM evals | AI-1 | ещё 8–12 недель после 1.0 |
| AI-3 Agent Engineering | Read-only tools, state, planning, guardrails и traces | AI-2 (Release 1.5) | входит в резерв Release 2.0 |
| AI-4 Agentic Portfolio (Release 2.0) | AgentOps, failure suite, safety, docs и demo | AI-3 | stretch: ещё 8–12 недель после 1.5 |

Связь milestone и учебных этапов фиксируется явно: `0.1 → этапы 0–1`, `0.2 → этап 2`,
`0.5 → этапы 3–4`, `0.7 → этап 5`, `0.9 → этапы 6–7`, `1.0 → этап 8`,
`AI-2 → Release 1.5`, `AI-4 → Release 2.0`.
Детальная последовательность учебных задач и экспериментов находится в
[Learning Plan](learning/learning-plan.md). Фактическая готовность этапов определяется не сроком,
а артефактами и критериями из [Delivery and Acceptance Plan](delivery/delivery-and-acceptance-plan.md).

## 6. План на один год

Персонализированный ориентир до Portfolio Release 1.0 — **30–40 недель**. Плановый диапазон до
Grounded LLM Release 1.5 — **38–52 недели**. Нижняя граница достижима только при подтверждённом
переносе базовых software engineering навыков и регулярном темпе; выявленные пробелы переводят
план к верхней границе без сокращения correctness, reproducibility и safety.

Приоритеты первого года:

1. **Обязательно:** закончить и опубликовать Portfolio Release 1.0.
2. **Цель при сохранении темпа:** закончить Grounded LLM Release 1.5.
3. **Stretch:** начать или закончить Agentic Release 2.0; при необходимости перенести его за
   пределы первого года.

После AI-1 и Release 1.5 оставшиеся оценки уточняются ADR на основании фактических evaluation,
latency, стоимости model API и доступного времени. Сроки не являются обещанием должности или
уровня.

## 7. Портфельные точки выхода

| Точка | Что уже можно показать | Карьерное позиционирование |
|---|---|---|
| 0.2 Batch MVP | Воспроизводимый end-to-end batch-срез, один запрос ClickHouse, lineage и первый benchmark | Ранний проектный checkpoint |
| 0.5 Reliable Batch | Airflow, DQ, backfill, recovery, Spark benchmark и ML-ready sample | Первый сильный checkpoint для откликов |
| 1.0 Portfolio Release | Завершённая Big Data Platform и ML-data consumer validation | Software Engineer, подтвердивший переход в Big Data / ML Data Engineering |
| 1.5 Grounded LLM Release | Grounded assistant, versioned knowledge и LLM evaluation | Дополнительная цель AI Data Engineer / LLM Data Engineer |
| 2.0 Agentic Release | Управляемый агент, tools, traces, safety и agent evaluation | Расширение в сторону AI Agent Engineer |

Позиционирование всегда формулируется как «пять лет коммерческой software development практики +
проверяемый Data/AI portfolio». Ни один релиз не позволяет заявлять пять лет коммерческого Data
Engineering опыта и не гарантирует должность автоматически.

## 8. Границы roadmap

Обязательный путь включает локальную production-like платформу, ML-ready data products, простой
batch forecast, Grounded LLM слой и управляемый read-only agent layer. Подробный перечень находится
в [Product Requirements](requirements/product-requirements.md).

Отдельный этап Data Platform Engineering, Kubernetes, production multi-tenancy, централизованный
IAM/secrets control plane, собственное обучение foundation-моделей, GPU-инфраструктура и сложные
multi-agent системы не входят в обязательный годовой путь. Они могут рассматриваться после
основных релизов отдельной версией roadmap.

## 9. Правила движения по roadmap

- новый этап не начинается без портфельного результата и защиты предыдущего;
- знакомая теория может быть пропущена только после практической диагностики;
- Definition of Done, эксперименты и доказательства не сокращаются из-за прошлого опыта;
- выбор технологии может изменяться через ADR, если сохраняется проверяемая компетенция;
- незавершённый обязательный релиз важнее добавления новой технологии или optional scope;
- статус выполнения обновляется только по существующим проверенным артефактам.

## 10. Управление изменениями

Новая версия Master Plan требуется при изменении:

- профессиональной цели или основной карьерной траектории;
- порядка обязательных этапов и релизов;
- обязательного годового scope;
- портфельных точек выхода;
- приоритетов или верхнеуровневых критериев релизов.

Изменения деталей внутри утверждённого маршрута выполняются в профильном документе и при
необходимости фиксируются ADR. Текущий `v1.7` является источником порядка и приоритетов;
[Project Status](project-status.md) — источником фактического состояния.

---

[Индекс документации](../INDEX.md) ·
[Далее: Product Requirements →](requirements/product-requirements.md)
