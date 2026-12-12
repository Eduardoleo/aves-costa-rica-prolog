"""Prueba de humo HTTP de Aves: levanta la app en 127.0.0.1:5001 con AVES_MODO_DEMO=1 (sin Azure)
y comprueba las rutas principales. Uso: python .github/scripts/smoke_http.py [repo] [python]"""
import json, os, subprocess, sys, time, urllib.request, urllib.error
repo = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
python = sys.argv[2] if len(sys.argv) > 2 else sys.executable
env = dict(os.environ, AVES_MODO_DEMO="1", PYTHONIOENCODING="utf-8")
for k in [k for k in env if k.startswith("AZURE_")]: env.pop(k)
p = subprocess.Popen([python, "src/Main/app.py"], cwd=repo, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
base = "http://127.0.0.1:5001"
def req(path, data=None, ctype="application/json"):
    body = None if data is None else (json.dumps(data).encode() if ctype == "application/json" else data.encode())
    r = urllib.request.Request(base + path, data=body, headers={"Content-Type": ctype} if body else {})
    try:
        with urllib.request.urlopen(r, timeout=10) as resp: return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e: return e.code, e.read().decode("utf-8", "replace")
ok = 0; fails = []
try:
    for _ in range(80):
        try: urllib.request.urlopen(base + "/", timeout=1); break
        except Exception: time.sleep(0.25)
    def check(name, cond):
        global ok
        if cond: ok += 1; print("PASS", name)
        else: fails.append(name); print("FAIL", name)
    s, b = req("/"); check("GET / 200", s == 200 and "<html" in b.lower())
    s, b = req("/busca"); check("GET /busca 200", s == 200)
    s, b = req("/buscar", {"color": "verde"}); data = json.loads(b) if s == 200 else None
    check("POST /buscar color=verde 200 con resultados", s == 200 and isinstance(data, list) and len(data) > 0)
    s, b = req("/buscar", {"color": "verde'), halt. %"}); check("POST /buscar inyección rechazada (400)", s == 400)
    s, b = req("/buscar", "no-json", "text/plain"); check("POST /buscar sin JSON 400", s == 400)
    s, b = req("/busca", "color=azul", "application/x-www-form-urlencoded"); check("POST /busca formulario 200", s == 200)
finally:
    p.terminate(); p.wait(timeout=10)
print(f"{ok} correctas, {len(fails)} fallidas"); sys.exit(1 if fails else 0)
