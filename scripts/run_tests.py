"""Запускает исходные тесты с отдельной копией комплектного сервера."""

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = ("127.0.0.1", 7000)
SERVER_URL = "http://127.0.0.1:7000"
READY = b"Server is running on http://localhost:7000"


def ensure_free_port() -> None:
    with socket.socket() as probe:
        if probe.connect_ex(ADDRESS) == 0:
            raise RuntimeError(f"Порт 7000 занят. Остановите сервер на {SERVER_URL}.")


def wait_for_server(process: subprocess.Popen, log: Path) -> None:
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Сервер завершился с кодом {process.returncode}.")
        # Сообщение именно нашей JVM исключает подключение к чужому серверу.
        if READY in log.read_bytes():
            with socket.create_connection(ADDRESS, timeout=1):
                return
        time.sleep(0.2)
    raise TimeoutError(f"Сервер {SERVER_URL} не запустился за 60 секунд.")


def stop_server(process: subprocess.Popen) -> None:
    if process.poll() is None:
        try:
            process.communicate(b"stop\n", timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def run_tests(directory: Path) -> int:
    for jar in (ROOT / "server").glob("*.jar"):
        shutil.copyfile(jar, directory / jar.name)
    log = directory / "server.log"
    ensure_free_port()
    print("java -jar HomeTask04Java.jar", flush=True)
    with log.open("wb") as stream:
        process = subprocess.Popen(
            ["java", "-jar", "HomeTask04Java.jar"],
            cwd=directory,
            stdin=subprocess.PIPE,
            stdout=stream,
            stderr=subprocess.STDOUT,
        )
    code = None
    try:
        wait_for_server(process, log)
        print(f"SERVER_URL={SERVER_URL} python -m pytest -q", flush=True)
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=ROOT,
            env={**os.environ, "SERVER_URL": SERVER_URL},
        )
        code = result.returncode
    finally:
        stop_server(process)
        print(f"Код завершения сервера {process.returncode}")
        if code != 0 or process.returncode != 0:
            print(log.read_text(encoding="utf-8", errors="replace"))
    return code or process.returncode


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sys.exit(run_tests(Path(tmp)))
