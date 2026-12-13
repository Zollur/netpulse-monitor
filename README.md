# NetPulse Monitor

![CI](https://github.com/Zollur/netpulse-monitor/actions/workflows/ci.yml/badge.svg)

Вебсистема моніторингу стану локальних комп'ютерних мереж, серверних вузлів та управління інцидентами SLA для навчальних лабораторій і малого бізнесу. Проєкт розроблено в межах наскрізного практикуму з дисципліни «Інженерія програмного забезпечення» (спеціальність F7 (123) Комп'ютерна інженерія, ЧДТУ).

## Структура репозиторію
- `docs/` — проєктна документація (`Project_Brief.docx`, `Vision_Document.docx`, `Specification_v0.1.docx`, `Team.docx`, `SRS.docx`, `project_plan.docx`, `test_plan.docx`, `PROJECT_PORTFOLIO.md`)
- `docs/diagrams/` — діаграми бізнес-процесів (BPMN 2.0) та архітектури (UML / PlantUML)
- `src/` — вихідний код системи (`netpulse`)
- `tests/` — модульні тести (`pytest`, патерн AAA)
- `.github/workflows/ci.yml` — автоматизований CI-конвеєр GitHub Actions

## Моделі процесів та Architecture (ЛР №4–№5)
- **BPMN 2.0 (процес моніторингу та обробки інцидентів):** [incident_monitoring_process.drawio](docs/diagrams/incident_monitoring_process.drawio) | [PNG](docs/diagrams/incident_monitoring_process.png)
- **Use Case Diagram:** [use_case.puml](docs/diagrams/use_case.puml) | [PNG](docs/diagrams/use_case.png)
- **Class Diagram:** [class.puml](docs/diagrams/class.puml) | [PNG](docs/diagrams/class.png)
- **Sequence Diagram:** [sequence_health_check.puml](docs/diagrams/sequence_health_check.puml) | [PNG](docs/diagrams/sequence_health_check.png)

## Локальний запуск тестів
```bash
pip install -r requirements.txt
pytest -v
```

## ������� ���������� SLA-����
```bash
pytest -v --cov=netpulse --cov-report=term-missing
```

