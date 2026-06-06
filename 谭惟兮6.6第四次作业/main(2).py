import cv2
import json
import os
from qr_tool import QrDetect
from img_source import VideoSource,CameraSource,ImgPhotoSource,RosSource

video_name = "qr_video.mp4"
json_file = "qr_id_record.json"
row1 = [1,2,3]
row2 = [4,5,6]
record = {}

def split_area(h, qr_data):
    mid = h / 2
    top, bot = [], []
    for q in qr_data:
        if q["cy"] < mid:
            top.append(q)
        else:
            bot.append(q)
    return top, bot

def set_id(top_list, bot_list):
    top_sort = sorted(top_list, key=lambda x:x["cx"])
    bot_sort = sorted(bot_list, key=lambda x:x["cx"])
    for i,q in enumerate(top_sort):
        if i>=len(row1):break
        num = row1[i]
        if num not in record:
            record[num] = {"text":q["text"],"cx":q["cx"],"cy":q["cy"]}
    for i,q in enumerate(bot_sort):
        if i>=len(row2):break
        num = row2[i]
        if num not in record:
            record[num] = {"text":q["text"],"cx":q["cx"],"cy":q["cy"]}

def save_json():
    with open(json_file,"w",encoding="utf-8") as f:
        json.dump(record,f,ensure_ascii=False,indent=4)

def load_json():
    if os.path.exists(json_file):
        with open(json_file,"r",encoding="utf-8") as f:
            return json.load(f)
    return {}

def draw_info(img, qr_data):
    for q in qr_data:
        x,y,w,h = q["x"],q["y"],q["w"],q["h"]
        cv2.rectangle(img,(x,y),(x+w,y+h),(0,255,0),2)
        find_id = None
        for num,info in record.items():
            if info["text"] == q["text"]:
                find_id = num
                break
        if find_id:
            msg = f"ID{find_id}:{q['text']}"
            cv2.putText(img,msg,(x,y-10),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,255),2)

def find_text(num):
    return record[num]["text"] if num in record else "empty"

def run():
    global record
    record = load_json()
    qr_tool = QrDetect()
    #source = VideoSource(video_name)
    source = CameraSource(0)
    #source = ImgFileSource("test.jpg")
    #source = RosSource()

    while True:
        frame = source.get_image()
        if frame is None:break
        h = frame.shape[0]
        qr_list = qr_tool.get_qr(frame)
        if qr_list:
            upper_qr,lower_qr = split_area(h,qr_list)
            set_id(upper_qr,lower_qr)
            draw_info(frame,qr_list)
        cv2.imshow("QR Tracking",frame)
        key = cv2.waitKey(10)&0xFF
        if key == 27:break
        save_json()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run()
    print("ID 1:",find_text(1))
    print("ID 2:",find_text(2))
    print("ID 3:",find_text(3))
    print("ID 4:",find_text(4))
    print("ID 5:",find_text(5))
    print("ID 6:",find_text(6))
