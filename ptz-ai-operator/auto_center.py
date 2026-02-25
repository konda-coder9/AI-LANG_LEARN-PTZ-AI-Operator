from __future__ import annotations
import time
from ptzoptics import snapshot_bytes, pulse_move, zoom, zoom_stop, ptz_stop
from vision_yolo import detect_person

def auto_center_person(
    max_steps: int = 40,
    sample_delay_s: float = 0.6,
    deadband: float = 0.07,
    min_area: float = 0.06,
    max_area: float = 0.22,
):
    """
    Keeps nudging camera until a person is roughly centered.
    deadband = allowed center error (0..1)
    area controls zoom in/out thresholds
    """
    for step in range(max_steps):
        frame = snapshot_bytes()
        det = detect_person(frame)

        if not det.has_person:
            # Search pattern: small sweep to the right; you can make this smarter later
            pulse_move("right", ms=300, pan_speed=10, tilt_speed=8)
            time.sleep(sample_delay_s)
            continue

        # Centering logic
        dx = det.cx - 0.5
        dy = det.cy - 0.5

        moved = False

        if dx < -deadband:
            pulse_move("left", ms=220, pan_speed=9, tilt_speed=8)
            moved = True
        elif dx > deadband:
            pulse_move("right", ms=220, pan_speed=9, tilt_speed=8)
            moved = True

        if dy < -deadband:
            pulse_move("up", ms=180, pan_speed=8, tilt_speed=9)
            moved = True
        elif dy > deadband:
            pulse_move("down", ms=180, pan_speed=8, tilt_speed=9)
            moved = True

        # Zoom control
        if det.area is not None and det.area < min_area:
            zoom("zoomin", speed=3); time.sleep(0.25); zoom_stop()
            moved = True
        elif det.area is not None and det.area > max_area:
            zoom("zoomout", speed=3); time.sleep(0.25); zoom_stop()
            moved = True

        if not moved:
            ptz_stop()
            return {
                "status": "centered",
                "step": step,
                "confidence": det.conf,
                "cx": det.cx,
                "cy": det.cy,
                "area": det.area,
            }

        time.sleep(sample_delay_s)

    ptz_stop()
    return {"status": "not_centered", "steps": max_steps}