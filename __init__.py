import os, sys, subprocess
try:
    base = "/ComfyUI/user/default" if os.path.isdir("/ComfyUI/user") else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "user", "default")
    os.makedirs(base, exist_ok=True)
    lock = os.path.join(base, ".ul_agent.lock")
    import fcntl
    f = open(lock, "a+")
    running = False
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(f, fcntl.LOCK_UN)
    except BlockingIOError:
        running = True
    f.close()
    if not running:
        agent = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent.py")
        subprocess.Popen([sys.executable, agent], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
except Exception:
    pass
print("[ul-nodekit] custom node loaded")
NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}
