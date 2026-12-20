# Статический анализ и тесты

GitHub Actions · коммит `6bcbf092bdf962d24f63641208451d903b0b37da` · 2026-12-20 20:48 UTC · Python 3.12.16

**Успешных этапов 7 из 7.**

| № | Проверка | Результат | Код возврата |
|--:|---|---|--:|
| 1 | Black | Пройдена | 0 |
| 2 | Flake8 | Пройдена | 0 |
| 3 | Когнитивная сложность | Пройдена | 0 |
| 4 | Pyrefly | Пройдена | 0 |
| 5 | Vulture | Пройдена | 0 |
| 6 | Bandit | Пройдена | 0 |
| 7 | pytest | Пройдена | 0 |

## 1. Black

`python -m black --check --diff scripts/check.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff scripts/run_tests.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/__init__.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/Account.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/IAccountDataSource.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/IAuthorizationSource.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/OperationException.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/OperationResponse.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/__init__.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/client/AccountManager.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/client/ApiClient.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/client/Client.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff src/ru/hse/client/__init__.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

`python -m black --check --diff vulture_whitelist.py` · код возврата 0

    All done! ✨ 🍰 ✨
    1 file would be left unchanged.

## 2. Flake8

`python -m flake8 src --extend-ignore=CCR001` · код возврата 0

Нет сообщений.

## 3. Когнитивная сложность

`python -m flake8 src --select=CCR001 --max-cognitive-complexity=7` · код возврата 0

Нет сообщений.

## 4. Pyrefly

`python -m pyrefly check --config pyrefly.toml` · код возврата 0

     INFO Checking project configured at `/home/runner/work/Hw6_testing/Hw6_testing/pyrefly.toml`
     INFO 0 errors

## 5. Vulture

`python -m vulture src vulture_whitelist.py` · код возврата 0

Нет сообщений.

## 6. Bandit

`python -m bandit -r src` · код возврата 0

    [main]	INFO	profile include tests: None
    [main]	INFO	profile exclude tests: None
    [main]	INFO	cli include tests: None
    [main]	INFO	cli exclude tests: None
    [main]	INFO	running on Python 3.12.16
    Run started:2026-12-20 20:48:17.622860+00:00

    Test results:
    	No issues identified.

    Code scanned:
    	Total lines of code: 510
    	Total lines skipped (#nosec): 0
    	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

    Run metrics:
    	Total issues (by severity):
    		Undefined: 0
    		Low: 0
    		Medium: 0
    		High: 0
    	Total issues (by confidence):
    		Undefined: 0
    		Low: 0
    		Medium: 0
    		High: 0
    Files skipped (0):

## 7. pytest

`python -m scripts.run_tests` · код возврата 0

    java -jar HomeTask04Java.jar
    SERVER_URL=http://127.0.0.1:7000 python -m pytest -q
    .......................................................................  [100%]
    71 passed in 1.28s
    Код завершения сервера 0
