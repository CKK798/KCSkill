"""Launch the built portable EXE and verify its local search endpoint."""
import json
import os
import queue
import re
import subprocess
import threading
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / "dist" / "KCSkill.exe"


def main() -> None:
    if not EXE.is_file():
        raise SystemExit(f"Executable not found: {EXE}")
    env = os.environ.copy()
    env["KCSSKILL_NO_BROWSER"] = "1"
    process = subprocess.Popen([str(EXE)], cwd=ROOT, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                               errors="replace", bufsize=1)
    lines: queue.Queue[str] = queue.Queue()
    threading.Thread(target=lambda: lines.put(process.stdout.readline()), daemon=True).start()
    try:
        try:
            ready = lines.get(timeout=20)
        except queue.Empty as exc:
            raise RuntimeError("KCSkill.exe did not become ready within 20 seconds") from exc
        match = re.search(r"http://127\.0\.0\.1:(\d+)/", ready)
        if not match:
            raise RuntimeError(f"KCSkill.exe failed to start: {ready.strip()}")
        base = f"http://127.0.0.1:{match.group(1)}"
        with urlopen(base + "/", timeout=5) as response:
            if response.status != 200 or b"KCSkill" not in response.read():
                raise RuntimeError("KCSkill.exe did not serve its interface")
        payload = json.dumps({"query": "ArkUI layout", "online": False}).encode()
        request = Request(base + "/api/search", data=payload,
                          headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request, timeout=10) as response:
            result = json.loads(response.read())
        if result.get("query") != "ArkUI layout" or result.get("online_searched") is not False:
            raise RuntimeError("KCSkill.exe search response did not match the request")
        if not isinstance(result.get("local_matches"), list):
            raise RuntimeError("KCSkill.exe returned an invalid local match list")
        print(f"EXE smoke test passed: page=200, matches={len(result['local_matches'])}")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        if process.stdout:
            process.stdout.close()


if __name__ == "__main__":
    main()
