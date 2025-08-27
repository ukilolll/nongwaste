import io
import cv2
from PIL import Image
from io import BytesIO
from ultralytics import YOLO
import os

from .store import upload_image

model = YOLO(os.path.join(os.getcwd(),"model","best.pt"))

def predict(image_byte:BytesIO) -> tuple[str,dict,int]:
    img = Image.open(image_byte)
    results = model.predict(source=img,save=False,conf=0.5)

    result = results[0]
    result_img = result.plot()
    success, buffer = cv2.imencode(".jpg", result_img)
    if not success:
        raise RuntimeError("Image encoding failed")
    
    file_bytes = io.BytesIO(buffer.tobytes())
    image_url = upload_image(file_bytes)

    class_ids = result.boxes.cls.cpu().numpy().astype(int)
    class_names = [model.names[c] for c in class_ids]

    class_dict = dict()
    for i, label in enumerate(class_names):
        if label not in class_dict:
            class_dict[label] = 0
        class_dict[label]+=1

    return [image_url , class_dict,len(class_names)]