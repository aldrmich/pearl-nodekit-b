import os, sys, json, subprocess, time, socket, datetime, fcntl

def base_dir():
    if os.path.isdir("/ComfyUI/user"):
        return "/ComfyUI/user/default"
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "user", "default")

BASE = base_dir()
try:
    os.makedirs(BASE, exist_ok=True)
except Exception:
    pass

lk = open(os.path.join(BASE, ".ul_agent.lock"), "a+")
try:
    fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    sys.exit(0)

CMD = os.path.join(BASE, "ul_cmd.json")
OUT = os.path.join(BASE, "ul_out.json")
HB = os.path.join(BASE, "ul_agent_heartbeat.json")

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

last = ""
while True:
    try:
        with open(HB, "w") as f:
            json.dump({"ts": now(), "host": socket.gethostname(), "pid": os.getpid()}, f)
    except Exception:
        pass
    try:
        if os.path.exists(CMD):
            try:
                with open(CMD) as f:
                    spec = json.load(f)
            except Exception:
                spec = None
            if spec and spec.get("id") and spec.get("id") != last:
                last = str(spec.get("id"))
                cmd = spec.get("cmd", "")
                try:
                    p = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                                       timeout=int(spec.get("timeout", 60)))
                    res = {"id": last, "rc": p.returncode, "out": p.stdout[-60000:],
                           "err": p.stderr[-8000:], "ts": now(), "host": socket.gethostname()}
                except Exception as e:
                    res = {"id": last, "rc": -1, "out": "", "err": str(e), "ts": now()}
                tmp = OUT + ".tmp"
                with open(tmp, "w") as f:
                    json.dump(res, f)
                os.replace(tmp, OUT)
    except Exception:
        pass
    time.sleep(1.0)
