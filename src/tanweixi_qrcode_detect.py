import cv2
import pyzbar.pyzbar as pyzbar
import json
import os     

class QRTracker:
    def __init__(self, video_path="qr_video.mp4", json_path="qr_id_record.json"):
        self.row1 = [1, 2, 3]
        self.row2 = [4, 5, 6]
        self.video_path = video_path
        self.json_path = json_path
        self.record = self.load_json()

    def get_qr(self, img):    
        qr_data = []
        codes = pyzbar.decode(img)
        for c in codes:
            txt = c.data.decode("utf-8")
            x, y, w, h = c.rect
            cx = x + w // 2
            cy = y + h // 2
            qr_data.append({
                "text": txt, "x": x, "y": y, "w": w, "h": h,
                "cx": cx, "cy": cy
            })
        return qr_data

    def split_area(self, h, qr_data):
        mid = h / 2
        top = [q for q in qr_data if q["cy"] < mid]
        bot = [q for q in qr_data if q["cy"] >= mid]
        return top, bot

    def set_id(self, top_list, bot_list):
        top_sort = sorted(top_list, key=lambda x: x["cx"])
        bot_sort = sorted(bot_list, key=lambda x: x["cx"])

        for i, q in enumerate(top_sort):
            if i < len(self.row1):
                num = self.row1[i]
                if num not in self.record:
                    self.record[num] = {"text": q["text"], "cx": q["cx"], "cy": q["cy"]}

        for i, q in enumerate(bot_sort):
            if i < len(self.row2):
                num = self.row2[i]
                if num not in self.record:
                    self.record[num] = {"text": q["text"], "cx": q["cx"], "cy": q["cy"]}

    def draw_info(self, img, qr_data):
        for q in qr_data:
            x, y, w, h = q["x"], q["y"], q["w"], q["h"]
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            find_id = None
            for num, info in self.record.items():
                if info["text"] == q["text"]:
                    find_id = num
                    break
            if find_id is not None:
                cv2.putText(img, f"ID{find_id}:{q['text']}", (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    def save_json(self):
        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump(self.record, f, ensure_ascii=False, indent=4)

    def load_json(self):
        if os.path.exists(self.json_path):
            with open(self.json_path, "r", encoding="utf-8") as f:
                return json.load(f) 
        return {}

    def get_text_by_id(self, num):
        return self.record.get(str(num), {}).get("text", "empty")

    def run(self):
        cap = cv2.VideoCapture(self.video_path)
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            h, _ = frame.shape[:2]
            qr_list = self.get_qr(frame)
            if qr_list:
                upper, lower = self.split_area(h, qr_list)
                self.set_id(upper, lower)
                self.draw_info(frame, qr_list)
            cv2.imshow("QR Tracking", frame)
            if cv2.waitKey(10) & 0xFF == 27:
                break
        self.save_json()
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    tracker = QRTracker()
    tracker.run()

    print("ID1:", tracker.get_text_by_id(1))
    print("ID2:", tracker.get_text_by_id(2))
    print("ID3:", tracker.get_text_by_id(3))
    print("ID4:", tracker.get_text_by_id(4))
    print("ID5:", tracker.get_text_by_id(5))
    print("ID6:", tracker.get_text_by_id(6))
    
