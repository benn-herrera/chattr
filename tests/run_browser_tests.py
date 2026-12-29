"""Run every tests/browser/*.py script against a throwaway local server.

Run from the repository root (`just test-browser`). The server binds free
loopback ports and uses an empty data directory under build/, both removed
afterwards.
"""
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BROWSER_DIR = ROOT / "tests" / "browser"
STARTUP_TIMEOUT = 30
SCRIPT_TIMEOUT = 600


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_until_up(server: subprocess.Popen, url: str) -> None:
    deadline = time.monotonic() + STARTUP_TIMEOUT
    while time.monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError(f"server exited early with status {server.returncode}")
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except OSError:
            pass
        time.sleep(0.25)
    raise RuntimeError(f"server did not answer 200 at {url} within {STARTUP_TIMEOUT}s")


def stop(server: subprocess.Popen) -> None:
    server.terminate()
    try:
        server.wait(timeout=10)
    except subprocess.TimeoutExpired:
        server.kill()
        server.wait()


def main() -> int:
    ports = [free_port() for _ in range(3)]
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="browser-tests-", dir=ROOT / "build") as tmp:
        data, uploads, log = Path(tmp) / "data", Path(tmp) / "uploads", Path(tmp) / "server.log"
        data.mkdir()
        uploads.mkdir()
        url = f"http://127.0.0.1:{ports[0]}"
        with log.open("w", encoding="utf-8") as log_file:
            server = subprocess.Popen(
                [sys.executable, "run.py", "--host", "127.0.0.1", "--port", str(ports[0]),
                 "--mcp-http-port", str(ports[1]), "--mcp-sse-port", str(ports[2]),
                 "--data-dir", str(data), "--upload-dir", str(uploads)],
                cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log_file, stderr=subprocess.STDOUT,
            )
            try:
                try:
                    wait_until_up(server, url + "/")
                except RuntimeError as exc:
                    stop(server)
                    print(f"{exc}\n--- server output ---\n{log.read_text(encoding='utf-8')}")
                    return 1
                failed = []
                # A script that names extra arguments after the URL takes them, e.g. phone_layout
                # takes the MCP HTTP port; one that names none gets the URL alone.
                arguments = {script: [url] for script in sorted(BROWSER_DIR.glob("*.py"))}
                arguments[BROWSER_DIR / "phone_layout.py"].append(str(ports[1]))
                for script, argv in arguments.items():
                    print(f"=== {script.name}", flush=True)
                    try:
                        status = subprocess.run(
                            [sys.executable, str(script), *argv], cwd=ROOT,
                            stdin=subprocess.DEVNULL, timeout=SCRIPT_TIMEOUT,
                        ).returncode
                    except subprocess.TimeoutExpired:
                        print(f"{script.name} timed out after {SCRIPT_TIMEOUT}s", flush=True)
                        status = 1
                    if status:
                        failed.append(script.name)
                if failed or server.poll() is not None:
                    if server.poll() is not None:
                        print(f"server exited during the run with status {server.returncode}")
                    print(f"--- server output ---\n{log.read_text(encoding='utf-8')}")
            finally:
                stop(server)
    if failed:
        print(f"browser tests failed: {', '.join(failed)}")
        return 1
    print("browser tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
