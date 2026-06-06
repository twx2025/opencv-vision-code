import pyzbar.pyzbar as pyzbar

class QrDetect:
    def get_qr(self, img):
        qr_data = []
        codes = pyzbar.decode(img)
        for c in codes:
            txt = c.data.decode("utf-8")
            x, y, w, h = c.rect
            cx = x + w // 2
            cy = y + h // 2
            qr_data.append({
                "text": txt,
                "x": x,
                "y": y,
                "w": w,
                "h": h,
                "cx": cx,
                "cy": cy
            })
        return qr_data
