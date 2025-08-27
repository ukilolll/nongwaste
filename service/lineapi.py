from io import BytesIO
import os
import requests

API = "https://api.line.me/v2/bot"
DATA_API = "https://api-data.line.me/v2/bot/message"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {os.getenv('CHANNEL_ACCESS_TOKEN')}"
}

def send_message(user_id: str, message: str):
    body = {
        "to": user_id,
        "messages": [{"type": "text", "text": message}]
    }
    response = requests.post(f"{API}/message/push", json=body, headers=HEADERS)
    print(response.status_code)
    response.raise_for_status() 

    
def send_image(user_id:str,image_name:str):
    print("in send_image",image_name)
    body = {
        "to": user_id,
        "messages": [
            {
            "type": "image",
            "originalContentUrl": image_name,
            "previewImageUrl": image_name,
            }
        ]
    }
    response = requests.post(f"{API}/message/push", json=body, headers=HEADERS)
    print(response.status_code)
    response.raise_for_status() 


def get_image(id:str) -> BytesIO:
    response = requests.get(f"{DATA_API}/{id}/content",headers=HEADERS)
    print(response.status_code)
    response.raise_for_status()
    return BytesIO(response.content)
