"""detect.py - CrowdGuard main application"""
import cv2,time
from ultralytics import YOLO
from camera.tracker import calculate_tracking_metrics
from camera.risk import calculate_risk
from camera.mqtt_publish import publish
from camera.config import PUBLISH_INTERVAL

model=YOLO("yolov8n.pt")
cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
if not cap.isOpened():
    raise RuntimeError("Could not open camera")

last_publish=0
prev=time.time()

while True:
    ret,frame=cap.read()
    if not ret:
        break
    results = model.track(
    frame,
    persist=True,
    tracker="bytetrack.yaml",
    classes=[0],      # Only detect persons
    conf=0.5,         # Confidence threshold
    verbose=False
)
    metrics=calculate_tracking_metrics(results)
    risk_data = calculate_risk(
    people_count=metrics["people_count"],
    fast_mover_ratio=metrics["fast_mover_ratio"],
    flow_consistency=metrics["flow_consistency"],
    growth_rate=metrics["growth_rate"]
    )

    for r in results:
        b=r.boxes
        ids=b.id.int().cpu().tolist() if b.id is not None else None
        for i,xy in enumerate(b.xyxy.cpu().tolist()):
            x1,y1,x2,y2=map(int,xy)
            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
            label="Person"
            if ids: label+=f" #{ids[i]}"
            cv2.putText(frame,label,(x1,max(20,y1-8)),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,255,0),2)

    now=time.time()
    fps=1/max(now-prev,1e-6)
    prev=now
    csi = round(100 - risk_data["panic_index"], 1)

    payload = {

    # -------------------------------
    # Crowd Metrics
    # -------------------------------

    "people_count": metrics["people_count"],
    "count": metrics["people_count"],

    "density": risk_data["density"],
    "occupancy": risk_data["occupancy"],

    # -------------------------------
    # Movement Analysis
    # -------------------------------

    "average_speed": metrics["average_speed"],
    "movement_status": metrics["movement_status"],
    "movement_score": metrics["movement_score"],

    "fast_movers": metrics["fast_movers"],
    "fast_mover_ratio": metrics["fast_mover_ratio"],

    # -------------------------------
    # Crowd Flow
    # -------------------------------

    "flow_direction": metrics["flow_direction"],
    "flow_consistency": metrics["flow_consistency"],

    "left": metrics["left"],
    "right": metrics["right"],
    "up": metrics["up"],
    "down": metrics["down"],

    # -------------------------------
    # Growth
    # -------------------------------

    "growth_rate": metrics["growth_rate"],

    # -------------------------------
    # Risk Assessment
    # -------------------------------

    "panic_index": risk_data["panic_index"],
    "risk": risk_data["risk"],
    "recommendation": risk_data["recommendation"],

    # -------------------------------
    # Stability
    # -------------------------------

    "csi": round(100 - risk_data["panic_index"], 1),

    # -------------------------------
    # Time
    # -------------------------------

    "timestamp": time.strftime("%H:%M:%S")
    }

    if now-last_publish>=PUBLISH_INTERVAL:
        publish(payload)
        last_publish=now

    info = [
    f"People: {payload['people_count']}",
    f"Density: {payload['density']:.2f}",
    f"Occupancy: {payload['occupancy']}%",
    f"Movement: {payload['movement_status']}",
    f"Avg Speed: {payload['average_speed']:.2f}",
    f"Fast Movers: {payload['fast_movers']}",
    f"Fast Ratio: {payload['fast_mover_ratio']}%",
    f"Direction: {payload['flow_direction']}",
    f"Flow Consistency: {payload['flow_consistency']}%",
    f"Growth: {payload['growth_rate']}",
    f"Panic Index: {payload['panic_index']}",
    f"Risk: {payload['risk']}",
    f"Action: {payload['recommendation']}",
    f"CSI: {payload['csi']}%",
    f"FPS: {fps:.1f}"
]
    y=30
    for t in info:
        cv2.putText(frame,t,(20,y),cv2.FONT_HERSHEY_SIMPLEX,0.65,(0,0,0),2)
        y+=28

    cv2.imshow("CrowdGuard AI",frame)
    k=cv2.waitKey(1)&0xFF
    if k==27 or k==ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
