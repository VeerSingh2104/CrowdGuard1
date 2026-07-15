import cv2
import time
from ultralytics import YOLO

from camera.tracker import calculate_tracking_metrics
from camera.risk import calculate_risk
from camera.mqtt_publish import publish
from camera.config import PUBLISH_INTERVAL

model = YOLO("camera/yolov8n.pt")


def process_video(input_path, output_path):
    
    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise Exception("Could not open video.")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    writer = cv2.VideoWriter(
        output_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    last_publish = 0

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        results = model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            classes=[0],
            conf=0.5,
            verbose=False
        )

        metrics = calculate_tracking_metrics(results)

        risk_data = calculate_risk(
            people_count=metrics["people_count"],
            fast_mover_ratio=metrics["fast_mover_ratio"],
            flow_consistency=metrics["flow_consistency"],
            growth_rate=metrics["growth_rate"]
        )

        payload = {

            "people_count": metrics["people_count"],
            "density": risk_data["density"],
            "occupancy": risk_data["occupancy"],

            "movement_status": metrics["movement_status"],
            "average_speed": metrics["average_speed"],

            "fast_movers": metrics["fast_movers"],
            "fast_mover_ratio": metrics["fast_mover_ratio"],

            "flow_direction": metrics["flow_direction"],
            "flow_consistency": metrics["flow_consistency"],

            "growth_rate": metrics["growth_rate"],

            "panic_index": risk_data["panic_index"],
            "risk": risk_data["risk"],
            "recommendation": risk_data["recommendation"],

            "timestamp": time.strftime("%H:%M:%S")
        }

        if time.time() - last_publish > PUBLISH_INTERVAL:

            publish(payload)

            last_publish = time.time()

        annotated = results[0].plot()

        y = 30

        info = [

            f"People: {payload['people_count']}",
            f"Panic Index: {payload['panic_index']}",
            f"Risk: {payload['risk']}",
            f"Direction: {payload['flow_direction']}",

        ]

        for text in info:

            cv2.putText(
                annotated,
                text,
                (20, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 0),
                2
            )

            y += 35

        writer.write(annotated)

    cap.release()
    writer.release()

    return payload