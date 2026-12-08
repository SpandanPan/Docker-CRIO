"""Nine checks on the RUNNING container. Start it first, then: python tools/verify.py"""
import ast
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "http://localhost:8000"


def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(URL + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        text = e.read().decode()
        try:
            return e.code, json.loads(text)
        except json.JSONDecodeError:
            return e.code, text


def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=True).stdout


def rejects(body):
    status, _ = call("/predict", body)
    return status == 422, f"got {status}, expected 422"


def same_as_batch():
    out = docker("run", "--rm", "qcare-model:0.1.0")
    batch = float(next(x for x in out.splitlines() if x.startswith("patient  1")).split()[3])
    status, body = call("/predict", good)
    api = body.get("probability") if isinstance(body, dict) else None
    return status == 200 and api == batch, f"API {api}, score.py {batch}"


def loaded_once():
    status, body = call("/health")
    if status != 200 or body.get("model_version") != "0.1.0":
        return False, f"/health gave {status} {body} (expected 200 and model_version 0.1.0)"
    tree = ast.parse((ROOT / "app" / "main.py").read_text(encoding="utf-8"))

    def loads(node):
        return sum(isinstance(n, ast.Call) and ast.unparse(n.func) == "joblib.load" for n in ast.walk(node))

    inside = sum(loads(n) for n in tree.body if getattr(n, "name", "") == "lifespan")
    return inside == 1 and loads(tree) == 1, "joblib.load should appear once, inside lifespan"


def layers():
    def get(image):
        return json.loads(docker("image", "inspect", image))[0]["RootFS"]["Layers"]

    base, api = get("qcare-model:0.1.0"), get("qcare-api:0.1.0")
    return api[: len(base)] == base and len(api) > len(base), "qcare-api is not built on this qcare-model"


good = json.loads((ROOT / "data" / "patient.json").read_text())
without_age = {k: v for k, v in good.items() if k != "age"}

CHECKS = [
    ("real patient matches score.py", same_as_batch),
    ("model loaded once at startup, version 0.1.0", loaded_once),
    ("qcare-api layers sit on qcare-model layers", layers),
    ("missing field -> 422", lambda: rejects(without_age)),
    ("extra field -> 422", lambda: rejects({**good, "shoe_size": 9})),
    ("text in a number -> 422", lambda: rejects({**good, "age": "sixty-seven"})),
    ("out of range -> 422", lambda: rejects({**good, "los_days": -3})),
    ("unknown category -> 422", lambda: rejects({**good, "department": "Astrology"})),
    ("empty value -> 422", lambda: rejects({**good, "insurance": None})),
]

passed = 0
for name, check in CHECKS:
    try:
        ok, why = check()
    except Exception as e:
        ok, why = False, f"{type(e).__name__}: {e}"
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"   <- {why}"))
print(f"\nverify: {passed} of {len(CHECKS)} checks pass")
sys.exit(0 if passed == len(CHECKS) else 1)
