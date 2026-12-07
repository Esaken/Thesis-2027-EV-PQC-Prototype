from contextlib import ExitStack
import csv
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

MODULES = ("ev.py", "evse.py", "server.py", "crypto.py", "logger.py")


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)

def start_service(stack, run_dir, script, ready_message):
    log_path = run_dir / f"{script}.log"
    with log_path.open("wb") as log:
        process = subprocess.Popen(
            [sys.executable, "-u", script], cwd=run_dir,
            stdout=log, stderr=subprocess.STDOUT,
        )
    stack.callback(stop, process)
    deadline = monotonic() + 10
    while monotonic() < deadline:
        output = log_path.read_text(encoding="utf-8", errors="replace")
        if process.poll() is not None:
            raise RuntimeError(f"{script} exited during startup:\n{output}")
        if ready_message in output:
            return
        sleep(0.1)
    raise TimeoutError(f"{script} did not become ready:\n{output}")

def run_authorization_demo(repo_root: Path):
    ev_ids = ("EV-001", "EV-002")
    for port in (5000, 5001):
        with socket.socket() as probe:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            try:
                probe.bind(("127.0.0.1", port))
            except OSError as error:
                raise RuntimeError(
                    f"Local port {port} is unavailable. Stop your manual demo servers and retry."
                ) from error

    with TemporaryDirectory(prefix="ev-authorization-") as directory, ExitStack() as stack:
        run_dir = Path(directory)
        for name in MODULES:
            shutil.copyfile(repo_root / name, run_dir / name)
        start_service(stack, run_dir, "server.py", "Management server listening")
        start_service(stack, run_dir, "evse.py", "Listening for EV messages")
        observed = {}
        for ev_id in ev_ids:
            result = subprocess.run(
                [sys.executable, "ev.py", ev_id], cwd=run_dir,
                capture_output=True, text=True, timeout=15, check=True,
            )
            prefix = "EVSE decision: "
            observed[ev_id] = next(
                (line[len(prefix):] for line in result.stdout.splitlines() if line.startswith(prefix)),
                "missing response",
            )
            print(result.stdout.strip())
        csv_path = run_dir / "results" / "authentication_log.csv"
        with csv_path.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))

    return observed, rows
