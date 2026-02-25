from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import cv2
from ultralytics import YOLO

@dataclass
class Detection:
    has_person: bool
    cx: float | None = None  # 0..1 center x
    cy: float | None = None  # 0..1 center y
    area: float | None = None  # 0..1 bbox area vs frame
    conf: float | None = None

# Small/fast model for learning
_MODEL = YOLO("yolov8n.pt")

def detect_person(jpeg_bytes: bytes, conf_th: float = 0.4) -> Detection:
    img_arr = np.frombuffer(jpeg_bytes, dtype=np.uint8)
    img = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)
    if img is None:
        return Detection(False)

    h, w = img.shape[:2]
    results = _MODEL.predict(img, verbose=False, conf=conf_th)

    # COCO 'person' class id = 0
    best = None
    for r in results:
        if r.boxes is None:
            continue
        for b in r.boxes:
            cls = int(b.cls[0].item())
            if cls != 0:
                continue
            conf = float(b.conf[0].item())
            x1, y1, x2, y2 = [float(v) for v in b.xyxy[0].tolist()]
            area = ((x2 - x1) * (y2 - y1)) / (w * h)
            cx = ((x1 + x2) / 2) / w
            cy = ((y1 + y2) / 2) / h
            cand = (conf, cx, cy, area)
            if best is None or cand[0] > best[0]:
                best = cand

    if best is None:
        return Detection(False)

    conf, cx, cy, area = best
    return Detection(True, cx=cx, cy=cy, area=area, conf=conf)