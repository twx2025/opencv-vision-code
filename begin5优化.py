import cv2
import numpy as np
import os

os.environ["OPENCV_LOG_LEVEL"] = "OFF"

history = []
max_history = 3

def detect_red_rectangle(frame):
    global history
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    lower_red1 = np.array([0, 80, 30])
    upper_red1 = np.array([20, 255, 255])
    lower_red2 = np.array([160, 80, 30])
    upper_red2 = np.array([180, 255, 255])

    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask1, mask2)

    kernel = np.ones((8, 8), np.uint8)
    red_mask = cv2.dilate(red_mask, kernel, iterations=2)
    red_mask = cv2.erode(red_mask, kernel, iterations=1)

    contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    max_area = 0
    best_x = best_y = best_w = best_h = 0

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 800:
            continue
        if area > max_area:
            max_area = area
            x, y, w, h = cv2.boundingRect(cnt)
            best_x = max(0, x - 2)
            best_y = max(0, y - 2)
            best_w = w + 4
            best_h = h + 4

    if max_area > 0:
        history.append((best_x, best_y, best_w, best_h))
        if len(history) > max_history:
            history.pop(0)

    if history:
        avg_x = int(np.mean([h[0] for h in history]))
        avg_y = int(np.mean([h[1] for h in history]))
        avg_w = int(np.mean([h[2] for h in history]))
        avg_h = int(np.mean([h[3] for h in history]))

        cv2.rectangle(frame, (avg_x, avg_y), (avg_x + avg_w, avg_y + avg_h), (255, 0, 0), 13)
        cx = avg_x + avg_w // 2
        cy = avg_y + avg_h // 2
        cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
        peri = (avg_w + avg_h) * 2
        text = f"Largest W:{avg_w}, H:{avg_h}, Perimeter:{peri:.2f}, Rectangle"
        cv2.putText(frame, text, (avg_x, avg_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        print(f"({cx}, {cy})")

    return frame

def main():
    video_path = "begin3.mp4"
    cap = cv2.VideoCapture(video_path)

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    scale = 0.3
    new_width = int(width * scale)
    new_height = int(height * scale)

    cv2.namedWindow("Detection", cv2.WINDOW_AUTOSIZE)
    cv2.resizeWindow("Detection", new_width, new_height)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter("output_detection.mp4", fourcc, fps, (new_width, new_height))

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.resize(frame, (new_width, new_height))
        frame = detect_red_rectangle(frame)
        out.write(frame)
        cv2.imshow("Detection", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    out.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
