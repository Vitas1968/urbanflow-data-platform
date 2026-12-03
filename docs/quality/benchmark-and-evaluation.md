# UrbanFlow — Benchmark and Evaluation Protocol

| Параметр | Значение |
|---|---|
| Версия | 1.1 |
| Статус | актуальный протокол измерений и evaluation |
| Дата | 2026-12-02 |
| Проверяемые цели | [Non-functional Requirements](../requirements/non-functional-requirements.md) |
| Критерии релизов | [Delivery and Acceptance Plan](../delivery/delivery-and-acceptance-plan.md) |

[← Learning Plan](../learning/learning-plan.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Delivery and Acceptance Plan →](../delivery/delivery-and-acceptance-plan.md)

## Назначение

Документ определяет общий способ получения воспроизводимых доказательств для data pipelines,
SQL, Spark, streaming, ML, LLM и agent layer. Конкретный отчёт создаётся на соответствующем этапе
и ссылается на версию кода, данных, runtime, конфигурации и контрольной машины.

## Общий протокол benchmark и evaluation

Каждый benchmark содержит:

- git commit или release version;
- версии компонентов;
- конфигурацию;
- версию Runtime Contract и локальный профиль;
- настроенные resource limits и версию resource budget;
- версию паспорта контрольной машины и её характеристики;
- источник, период и число записей;
- число partitions и workers;
- cold и warm run;
- минимум три повторения, если это применимо;
- duration и p50/p95;
- shuffle, spill и file count для Spark;
- CPU, RAM и storage metrics;
- peak-to-budget comparison и зафиксированные превышения;
- вывод и ограничения.

Основные метрики:

- records/s и events/s;
- batch duration;
- end-to-end streaming latency;
- Kafka consumer lag;
- rejected/quarantined records;
- storage size и compression ratio;
- ClickHouse query latency;
- recovery time;
- feature generation duration;
- ML dataset row count, null rate и checksum;
- leakage test results;
- scoring throughput и prediction reproducibility;
- experiment/model tracking metadata: параметры, метрики, dataset version, Git SHA и model artifact;
- стоимость cluster experiment.

Для LLM и agent evaluations дополнительно фиксируются:

- evaluation dataset version и список cases;
- model/provider identifier и доступные параметры конфигурации;
- prompt, knowledge index и tool contract versions;
- retrieval strategy и embedding/index versions, если используется vector или hybrid retrieval;
- retrieval quality metrics: минимум Recall@k и MRR либо обоснованная альтернатива;
- factual correctness, groundedness и citation correctness;
- structured-output validity и refusal correctness;
- task success, trajectory и tool-call correctness;
- policy violations и unsafe attempts;
- latency, token usage и стоимость всего run и корректного результата;
- raw output и traces только после redaction;
- evaluator type, rubric и ограничения автоматической оценки.

LLM-as-a-judge не является единственным источником оценки. Критические факты, permissions и запрещённые действия проверяются детерминированно; ручная выборочная проверка используется для калибровки rubric.

## Применение

Каждый benchmark или evaluation report должен:

1. называть проверяемое требование или гипотезу;
2. фиксировать входные данные, manifest, код, конфигурацию и окружение;
3. отделять baseline от варианта изменения;
4. сохранять сырые результаты или трассы, достаточные для проверки вывода;
5. сравнивать результат с NFR или release criterion;
6. фиксировать ограничения, а не только успешный показатель.

Изменение порога без нового измерения не допускается. Допустимый пересмотр начальной цели
оформляется ADR и синхронизируется с NFR и критериями приёмки.

---

[← Learning Plan](../learning/learning-plan.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Delivery and Acceptance Plan →](../delivery/delivery-and-acceptance-plan.md)
