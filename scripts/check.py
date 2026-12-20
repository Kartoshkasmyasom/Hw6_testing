"""Последовательно запускает проверки и собирает общий отчёт."""

import os
import platform
import shlex
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from textwrap import indent

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "static-analysis.md"


def black_commands() -> list[str]:
    # Для --diff сразу по нескольким файлам Black требует локальный сокет.
    files = [
        path for folder in ("src", "scripts") for path in (ROOT / folder).rglob("*.py")
    ]
    files.append(ROOT / "vulture_whitelist.py")
    return [
        f"black --check --diff {shlex.quote(path.relative_to(ROOT).as_posix())}"
        for path in sorted(files)
    ]


CHECKS = (
    ("Black", black_commands()),
    ("Flake8", ["flake8 src --extend-ignore=CCR001"]),
    (
        "Когнитивная сложность",
        ["flake8 src --select=CCR001 --max-cognitive-complexity=7"],
    ),
    ("Pyrefly", ["pyrefly check --config pyrefly.toml"]),
    ("Vulture", ["vulture src vulture_whitelist.py"]),
    ("Bandit", ["bandit -r src"]),
    ("pytest", ["scripts.run_tests"]),
)


def run_check(command: str) -> tuple[int, str]:
    env = os.environ.copy()
    # Pyrefly ищет интерпретатор в PATH даже при запуске через python -m.
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]
    env.update(NO_COLOR="1", PYTHONUTF8="1")
    result = subprocess.run(
        [sys.executable, "-m", *shlex.split(command)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    )
    return result.returncode, result.stdout


def run_stage(commands: list[str]) -> tuple[int, str]:
    """Сохраняем вывод всех команд и первый ненулевой код этапа."""
    exit_code = 0
    logs = []
    for command in commands:
        print(f"python -m {command}", flush=True)
        code, output = run_check(command)
        exit_code = exit_code or code
        print(output, end="")
        print(f"Код возврата {code}\n", flush=True)
        logs.extend(
            [
                f"`python -m {command}` · код возврата {code}",
                indent(output.rstrip(), "    ") or "Нет сообщений.",
            ]
        )
    return exit_code, "\n\n".join(logs)


def main() -> int:
    started = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    source = "Локальный запуск"
    if os.getenv("GITHUB_ACTIONS") == "true":
        source = f"GitHub Actions · коммит `{os.environ['GITHUB_SHA']}`"

    rows = ["| № | Проверка | Результат | Код возврата |", "|--:|---|---|--:|"]
    details = []
    passed = 0
    for index, (name, commands) in enumerate(CHECKS, start=1):
        print(f"[{index}/{len(CHECKS)}] {name}", flush=True)
        code, output = run_stage(commands)
        status = "Пройдена" if code == 0 else "Ошибка"
        passed += int(code == 0)
        rows.append(f"| {index} | {name} | {status} | {code} |")
        details.extend([f"## {index}. {name}", output])

    report = [
        "# Статический анализ и тесты",
        f"{source} · {started} · Python {platform.python_version()}",
        f"**Успешных этапов {passed} из {len(CHECKS)}.**",
        "\n".join(rows),
        *details,
    ]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n\n".join(report) + "\n", encoding="utf-8")
    print(f"Отчёт сохранён в {REPORT.relative_to(ROOT)}")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
