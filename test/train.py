from ultralytics import YOLO

# โหลด pretrained YOLOv8 segmentation model
model = YOLO("yolov8s-seg.pt")

# Path ของ dataset.yaml
data_path = f"C:\\Users\\DELL\\Downloads\\Plastic_recyclable_detectionv2\\data.yaml"


try:
    result = model.train(
        data=data_path,
        epochs=1,
        imgsz=640,
        batch=8,
        device="cpu",
        project=r"model",  # 📌 path หลักที่จะเก็บ
        name="plastic_segmentation"             # 📌 ชื่อโฟลเดอร์ย่อย
    )
    
except Exception as e:
    print(e.with_traceback())
