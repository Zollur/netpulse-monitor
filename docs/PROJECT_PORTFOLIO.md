# Project Portfolio: NetPulse Monitor

## Команда
| Учасник | Роль |
|---------|------|
| Здобувач(ка) ОП «Комп’ютерні системи та мережі» (`hopromakhovafitis23-cmyk`) | Project Lead / Full-Stack Developer / QA & DevOps Analyst |

## Репозиторій
- GitHub: https://github.com/hopromakhovafitis23-cmyk/netpulse-monitor
- CI Status: ![CI](https://github.com/hopromakhovafitis23-cmyk/netpulse-monitor/actions/workflows/ci.yml/badge.svg)

## Артефакти за лабораторними роботами
| ЛР | Тема | Документи / Артефакти | Посилання |
|----|------|-----------------------|-----------|
| ЛР1 | Ідея та середовище | Бріф, Бачення, Специфікація v0.1, Команда | [docs/](../docs/) |
| ЛР2 | Вимоги (SRS) | SRS.docx, 10 User Stories, GitHub Issues | [docs/SRS.docx](SRS.docx) |
| ЛР3 | Планування (Agile) | GitHub Projects, Kanban, Діаграма Ганта, project_plan.docx | [docs/project_plan.docx](project_plan.docx) |
| ЛР4 | Моделювання BPMN | BPMN 2.0 діаграма процесу інцидентів | [docs/diagrams/incident_monitoring_process.drawio](diagrams/incident_monitoring_process.drawio) |
| ЛР5 | Архітектура UML | Use Case, Class, Sequence діаграми (PlantUML) | [docs/diagrams/](diagrams/) |
| ЛР6 | Розробка (Git) | Feature branch `feature/us-001-node-health-monitoring`, PR #1, Code Review | [src/netpulse/](../src/netpulse/) |
| ЛР7 | Метрики та рефакторинг | Зниження CC (16 → 4), Early Return, SRP, DIP, Named Constants | [docs/diagrams/metrics_comparison.png](diagrams/metrics_comparison.png) |
| ЛР8 | Тестування | Тест-план (10 TC), 20+ unit-тестів `pytest` (патерн AAA) | [docs/test_plan.docx](test_plan.docx) / [tests/](../tests/) |
| ЛР9 | CI/CD та захист | GitHub Actions workflow, Status Badge, Project Portfolio | [.github/workflows/ci.yml](../.github/workflows/ci.yml) |

## Ключові рішення проєкту
- Обрано архітектуру з інверсією залежностей (`AlertDispatcher` interface) для ізольованого unit-тестування без реальних мережевих викликів.
- Впроваджено лічильник послідовних збоїв (`consecutive_failures`) для усунення хибних тривог (flapping).
- Застосовано GitHub Flow із Conventional Commits та автоматизованою перевіркою на кожному PR через GitHub Actions.

## Використання ШІ у проєкті
- **ЛР1:** Генерація та оцінка 5 ідей у сфері ІТ та мережевих систем, вибір ідеї `NetPulse Monitor`.
- **ЛР2:** Генерація 10 User Stories (Connextra + GWT), аудит вимог на повноту (виявлено необхідність анти-flapping).
- **ЛР3:** Пріоритизація беклогу за MoSCoW та ідентифікація 5 ключових ризиків проєкту.
- **ЛР4:** Покроковий сценарій BPMN та логічний аудит діаграми (додано повторне очікування 10 с та шлюзи злиття).
- **ЛР5:** Генерація шаблонів PlantUML (Use Case, Class, Sequence) із ручним виправленням типів відношень та кратностей.
- **ЛР6:** Генерація початкових фрагментів коду та автоматизований Code Review (виявлено edge cases із `bool` у `validate_port` та `None` у `validate_host`).
- **ЛР7:** Аудит метрик якості та рефакторинг за SOLID/DRY (зниження цикломатичної складності з 16 до 4).
- **ЛР8:** Генерація розширених тест-кейсів та критичний аналіз на ризик *false-positive* тестів.
- **ЛР9:** Генерація YAML-конфігурації GitHub Actions із ручною перевіркою версій actions та кроків.
