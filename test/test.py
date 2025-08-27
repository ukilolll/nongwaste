from dotenv import load_dotenv
load_dotenv(r"config\.env")

from ultralytics import YOLO
import cv2
import matplotlib.pyplot as plt
import os

# โหลดโมเดล

model = YOLO(r"C:\Users\DELL\Downloads\plastic_segmentation_final_plus_small\plastic_segmentation_final_plus_small\weights\best.pt")
# ทำการพยากรณ์
results = model.predict(
    source=r"test\images\777bab1d-8749-4303-a8d4-9195beeacaf7.jpg",
    save=False,
    conf=0.6,
    # project=r"C:\Users\DELL\Downloads\codding\bot\images",
    # name="test",
    
)
# ดึงภาพที่มี segmentation overlay
result = results[0]
result.save(filename=r"test\images\result.jpg")
# Get class IDs for each detection
class_ids = result.boxes.cls.cpu().numpy().astype(int) # type: ignore
# Map IDs to class names
class_names = [model.names[c] for c in class_ids]
# Print total detections
class_dict = dict()

for i, label in enumerate(class_names):
    if label not in class_dict:
        class_dict[label] = 0
    class_dict[label]+=1

text = f"เจอพลาสติก {len(class_ids)} ชิ้น\n"

for name,amount in class_dict.items():
    text += name
    if name == 'HDPE Plastic' or 'PET Bottle':
        text+="(รีไซเคิลได้)"
    else:
        text+="(รีไซเคิลไม่ได้ )"
    text += f" จำนวน {amount} ชิ้น\n"

print(text)

segmented_img = result.plot()  # คืนค่าเป็น numpy array (BGR)
# แสดงภาพ
plt.imshow(cv2.cvtColor(segmented_img, cv2.COLOR_BGR2RGB))
plt.axis("off")
plt.show()
