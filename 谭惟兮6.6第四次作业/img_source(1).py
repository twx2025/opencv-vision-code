import cv2
from abc import ABC, abstractmethod

class BaseImageSource(ABC):
    @abstractmethod
    def get_image(self):
        pass

#1 本地视频
class VideoSource(BaseImageSource):
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path)
    def get_image(self):
        ret, frame = self.cap.read()
        return frame if ret else None

#2 摄像头
class CameraSource(BaseImageSource):
    def __init__(self, dev=0):
        self.cap = cv2.VideoCapture(dev)
    def get_image(self):
        ret, frame = self.cap.read()
        return frame if ret else None

#3 单张图片
class ImgPhotoSource(BaseImageSource):
    def __init__(self, path):
        self.path = path
    def get_image(self):
        return cv2.imread(self.path)

#4 ROS话题图像（第四个接口）
class RosSource(BaseImageSource):
    def __init__(self):
        self.img = None
    def get_image(self):
        return self.img
