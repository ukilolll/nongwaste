from io import BytesIO
import os
from google.cloud import storage
import uuid
import firebase_admin
from firebase_admin import credentials, db
import threading
from datetime import datetime, timezone

from .lineapi import send_message

#set up firebase
key_path = os.path.join(os.getcwd(),"config",str(os.getenv("FIREBASE_KEY_NAME")))
database_name = os.getenv("FIREBASE_DATABASE_URL") 

cred = credentials.Certificate(key_path)
firebase_admin.initialize_app(cred, {
    'databaseURL': database_name
})

#set up google cloud storage
key_name = os.getenv("GOOGLE_STORAGE_KEY_NAME")
key_path = os.path.join(os.getcwd(),"config",key_name)
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = key_path
bucket_name = os.getenv("GCS_BUCKET")

client = storage.Client()
bucket = client.bucket(bucket_name)

def upload_image(flie:BytesIO)->str:
    name = str(uuid.uuid4())
    blob = bucket.blob(f"{name}.jpg")
    blob.upload_from_file(flie)
    url = f"https://storage.googleapis.com/linebot_waste/{name}.jpg"
    print("Uploaded: ",url)
    return url

class LocalStorage:
    def __init__(self):
        self.user_states: dict[str, dict[str, any]] = {}

    def create_location(self,state):
        db.reference("/locations").push(state)

    def create_state(self,user_id):
        with threading.Lock():
            self.user_states[user_id] = {
                "description":"",
                "image":"",
                "location":"",
            }
            print(self.user_states)

    def state_exist(self, user_id: str) -> dict[str, any] | None:
        with threading.RLock():
            print(self.user_states)
            return self.user_states.get(user_id)
    
    def delete_state(self, user_id: str):
        with threading.Lock():
            if user_id in self.user_states:
                del self.user_states[user_id]
            print(self.user_states)

    def update_state(self, user_id: str, key: str, value: str):
        with threading.Lock():
            if user_id in self.user_states:
                self.user_states[user_id][key] = value
                print(f"Updated: {user_id}/{key} -> {value}")
            else:
                print(f"User {user_id} not found")
            print(self.user_states)

    def chack_state(self, user_id: str, state: dict[str, any]):
        with threading.RLock():
            complete = True
            for v in self.user_states[user_id].values():
                if v == "":
                    complete = False

            if complete:
                self.delete_state(user_id)
                state["delete_at"] = False
                if state["description"] == "ไม่":
                    state["description"] = "-"
                self.create_location(state)
                send_message(user_id,"เก็บข้อมูลของคุณเรียบร้อยแล้ว ขอบคุณที่แจ้งให้ทราบ")

    def handle_state(self, user_id: str, new_state: str, new_state_data: str) -> bool:
        all_state_data = self.state_exist(user_id)
        if all_state_data:
            self.update_state(user_id, new_state, new_state_data)
            self.chack_state(user_id, all_state_data)
            return True
        return False

class DataBase:
    ref =  db.reference("/")
    def create_db(self,name):
        db.reference("/").update({name:"null"})

    def get_admin_data(self) -> any:
        refloc = db.reference("/").child("locations")
        refcu = db.reference("/").child("clean_ups")
        try:
            snapshot_loc = refloc.order_by_child("delete_at").equal_to(False).get() or {}
            snapshot_cu = refcu.order_by_child("delete_at").equal_to(False).get() or {}
            print(snapshot_loc)
        except Exception as e:
            print("Error fetching data:", e)
            return {"locations": [], "clean_ups": []}

        return {
            "locations": [{"id": k, **v} for k, v in snapshot_loc.items()],
            "clean_ups": [{"id": k, **v} for k, v in snapshot_cu.items()]
        }

    def push_data(self,name,data):
        ref = db.reference("/").child(name)
        ref.push(data)

    def delete_data(data: dict):
        now_utc = datetime.now(timezone.utc)
        timestamp = now_utc.isoformat(timespec='milliseconds').replace("+00:00", "Z")

        updates = {
            f"/locations/{data['location_id']}/delete_at": timestamp,
            f"/clean_ups/{data['clean_up_id']}/delete_at": timestamp,
        }

        ref = db.reference("/")
        ref.update(updates)

# create_location({'description': 'key', 'image': 'http://image1', 'location': {'lat': 69.7367, 'lng': 420.5231}})

