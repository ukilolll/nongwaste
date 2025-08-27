import os
import time

root = r"C:\Users\DELL\Downloads\Plastic_recyclable_detectionv3"
 
for split in ["train", "valid", "test"]:
    img_dir = os.path.join(root, split, "images")
    lbl_dir = os.path.join(root, split, "labels")

    # print(f"\nChecking {split}...")
    for img in os.listdir(img_dir):
        base = os.path.splitext(img)[0]
        label_file = os.path.join(lbl_dir, base + ".txt")

        if not os.path.exists(label_file):
            print(f"❌ ไม่มี label: {img}")
        else:
            size = os.path.getsize(label_file)
            if size == 0:
                print(f"⚠️ label ว่าง: {img}")
            else:
                delete = False
                with open(label_file) as f:
                    line = f.readline().strip().split()
                    if len(line) <= 5:
                        print(f"⚠️ label อาจเป็น detection format: {img}")
                        delete = True
                if delete:
                    os.remove(label_file)
                    os.remove(os.path.join(img_dir,img))