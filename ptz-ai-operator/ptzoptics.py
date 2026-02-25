from __future__ import annotations
import time
import requests
from config import CAMERA_IP, AUTH

BASE = f"http://{CAMERA_IP}"

# PTZOptics HTTP-CGI:
# /cgi-bin/ptzctrl.cgi?ptzcmd&[action]&[panSpeed]&[tiltSpeed]
# /cgi-bin/ptzctrl.cgi?ptzcmd&[action]&[zoomSpeed]
# /cgi-bin/ptzctrl.cgi?ptzcmd&poscall&[n]
# /cgi-bin/ptzctrl.cgi?ptzcmd&posset&[n]
# Snapshot: /snapshot.jpg

def _get(url: str, timeout: float = 3.0):
    r = requests.get(url, auth=AUTH, timeout=timeout)
    r.raise_for_status()
    return r

def snapshot_bytes(timeout: float = 5.0) -> bytes:
    r = _get(f"{BASE}/snapshot.jpg", timeout=timeout)
    return r.content

def snapshot_to_file(path: str = "latest.jpg") -> str:
    data = snapshot_bytes()
    with open(path, "wb") as f:
        f.write(data)
    return path

def ptz_move(action: str, pan_speed: int = 12, tilt_speed: int = 10):
    url = f"{BASE}/cgi-bin/ptzctrl.cgi?ptzcmd&{action}&{pan_speed}&{tilt_speed}"
    return _get(url)

def ptz_stop():
    # ptzstop exists in PTZOptics HTTP-CGI spec
    return ptz_move("ptzstop", 1, 1)

def zoom(action: str, speed: int = 4):
    url = f"{BASE}/cgi-bin/ptzctrl.cgi?ptzcmd&{action}&{speed}"
    return _get(url)

def zoom_stop():
    return zoom("zoomstop", 1)

def preset_call(n: int):
    url = f"{BASE}/cgi-bin/ptzctrl.cgi?ptzcmd&poscall&{n}"
    return _get(url)

def preset_set(n: int):
    url = f"{BASE}/cgi-bin/ptzctrl.cgi?ptzcmd&posset&{n}"
    return _get(url)

def pulse_move(action: str, ms: int = 250, pan_speed: int = 12, tilt_speed: int = 10):
    """Move briefly, then stop (prevents runaway motion)."""
    ptz_move(action, pan_speed, tilt_speed)
    time.sleep(ms / 1000)
    ptz_stop()