# ДЗ 6. Статический анализ и CI

Клиент управляет аккаунтами и выполняет операции с балансом через учебный Java-сервер. В проекте сохранены исходные тесты и конфигурация Pyrefly.

[Аналитический отчёт](reports/analytical_report.md) · [Запуски GitHub Actions](https://github.com/Kartoshkasmyasom/Hw6_testing/actions)

## Запуск проверок

Понадобятся Python 3.12, Java 21 в PATH и свободный локальный порт 7000. Команды выполняются из корня проекта.

**Windows, PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/check.py
```

**Linux или macOS**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python scripts/check.py
```

Скрипт по очереди выполняет Black, Flake8, проверку когнитивной сложности, Pyrefly, Vulture, Bandit и pytest. При ошибке он собирает результаты остальных шагов, сохраняет отчёт в `reports/static-analysis.md` и возвращает ненулевой код. Если все шаги успешны, код равен нулю.

Для отдельного прогона тестов запустите `python -m scripts.run_tests` из активированного виртуального окружения. Скрипт сам запускает `server/HomeTask04Java.jar` во временном каталоге, дожидается готовности сервера, передаёт pytest адрес через `SERVER_URL` и завершает процесс. Каждый прогон получает чистую базу.

## GitHub Actions

Проверки запускаются при push и pull_request. Фактический отчёт с выводом команд и кодами возврата публикуется в сводке запуска и в артефакте `static-analysis-report`.

Аналитическая часть находится в `reports/analytical_report.md`. Для сдачи скачайте фактический отчёт из успешного запуска GitHub Actions.
