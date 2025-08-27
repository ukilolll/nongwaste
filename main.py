from io import BytesIO
import os
from dotenv import load_dotenv
load_dotenv(r"config\.env")

from fastapi import FastAPI, Request, HTTPException,Form,File,UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from service.lineapi import send_message,send_image,get_image,DATA_API
from service.model import predict
from service.store import LocalStorage , DataBase ,upload_image

state = LocalStorage()
db = DataBase()
#fastapi dev main.py --port 3000
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[f"{os.getenv("ORIGIN")}",],
    allow_credentials=True,  
    allow_methods=["*"],     
    allow_headers=["*"], 
)

@app.get("/admin/clean")
async def get_mark():
    try:
        return JSONResponse(content=db.get_admin_data(),status_code=200)
    except Exception as e:
        print(e.with_traceback())
        raise HTTPException(status_code=500, detail="internal server error")

class delete_mark_body(BaseModel):
    clean_up_id:str
    location_id:str

@app.delete("/admin/clean")
async def delete_mark(body:delete_mark_body):
    try:
        print(body.json())
        db.delete_data({"location_id":body.location_id,"clean_up_id":body.clean_up_id})
        return JSONResponse("deleted",200)
    except Exception as e:
        print(e.with_traceback())
        raise HTTPException(status_code=500, detail="internal server error")

@app.post("/clean")
async def clean_up_mark(location_id: str = Form(...), image: UploadFile = File(...)):
    try:
        file_content = await image.read()
        print(location_id)
        print(image.filename)
        image_url = upload_image(BytesIO(file_content))
        db.push_data("clean_ups",{
            "location_id":location_id,
            "image":image_url,
            "delete_at":False,
        })

        return JSONResponse("created",201)
    except Exception as e:
        print(e.with_traceback())
        raise HTTPException(status_code=500, detail="internal server error")
    
manual ='''ยินดีตอนรับสู่ chat bot nong waste
ดูพิกัสที่มีขยะ ผ่านเว็ป https://nongwaste.ukilolll.com/ ได้เลย
chat bot นี่
สามารถส่งรูปขยะมาเพื่อให้ ai แยกขยะพลาสติกที่recycleได้ และ
สามารถส่งพิกัสขยะลงเว็ปได้ 
ต้องการส่งพิกัสให้ข้อความว่า "ส่งพิกัด" 
โดยจะให้ต้องส่ง
-รูป
-พิกัส
-ข้อความอธิบาย(ใส่ก็ได้)
พอใส่ครบแล้วระบบจะเก็บข้อมูลให้
ต้องการยกเลิกการส่งพิกัสให้ข้อความว่า "ยกเลิก"
'''

@app.post("/webhook")
async def webhook(request: Request):
    try:
        body = await request.json()
        print(request)
        events = body.get("events", []) # type: ignore

        if not events:
            return JSONResponse(content="ok")

        for event in events:
            if not event["type"] == "message":
                return JSONResponse(content="not handle")

            user_id = event["source"]["userId"]

            if event["message"]["type"] == "text":
                text = event["message"]["text"]
                message = ""

                if text == "ส่งพิกัด":
                    if state.state_exist(user_id):
                        message = "ระบบได้กำลังดำเนินการแล้ว"
                    else:
                        state.create_state(user_id)
                        message = '''โปรดส่งรูป,ส่งพิกัด,และเขียนส่งคำอธิบาย\n(ถ้าไม่ต้องการอธิบายให้เขียนส่งคำว่า"ไม่")'''

                elif text == "ยกเลิก":
                    state.delete_state(user_id)
                    message = "ยกเลิกบอกพิกัดแล้ว"

                else:
                    if state.handle_state(user_id,"description",text):
                        message = "เก็บคำอธิบาย คุณไว้แล้ว"
                    else:
                        message = manual

                send_message(user_id,message)
                return JSONResponse(content="got message")

            if event["message"]["type"] == "image":
                id = event["message"]["id"]
                #if user use บอกพิกัด
                state_data = state.state_exist(user_id)
                if state_data:
                    image_byte = get_image(id)
                    url = upload_image(image_byte)
                    state.update_state(user_id, "image", url)
                    state.chack_state(user_id, state_data)
                    send_message(user_id,"ก็รูปภาพ คุณไว้แล้ว")
                    return JSONResponse(content="got message")
                
                #use ai model
                image_byte = get_image(id)
                image_url , class_dict ,total = predict(image_byte)
                if total == 0:
                    send_message(user_id,"model ไม่ตรวจพบพลาสติก😔")
                    return JSONResponse(content="got message")

                text = f"เจอพลาสติก {total} ชิ้น\n"
                for name,amount in class_dict.items():
                    text += name
                    if name == 'Single-Use-Plastic' or name == 'Multi-layer Plastic':
                        text+="(รีไซเคิลไม่ได้❌)"
                    else:
                        text+="(รีไซเคิลได้✅)"
                    text += f" จำนวน {amount} ชิ้น\n"
                
                send_image(user_id,image_url)
                send_message(user_id,text)
                return JSONResponse(content="got message")
            
            if event["message"]["type"] == "location":
                if state.handle_state(user_id,"location",{
                        "lat":event["message"]["latitude"],
                        "lng":event["message"]["longitude"]
                    }):
                    send_message(user_id,"ก็พิกัดคุณไว้แล้ว คุณไว้แล้ว")

                return JSONResponse(content="got message")

            return JSONResponse(content="ok") 
        
    except Exception as e:
        print(e.with_traceback())
        raise HTTPException(status_code=500, detail="internal server error")
    
def main():
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=3000, reload=True)

if __name__ == "__main__":
    main()
    # from service.store import DataBase
    # from datetime import datetime, timezone
    # now_utc = datetime.now(timezone.utc)
    # timestamp = now_utc.isoformat(timespec='milliseconds') + 'Z' # Add 'Z' for UTC
    # db = DataBase()
    # db.ref.child("clean_ups").child("-OXNjzhZRX7eGfcs6qfy").child("delete_at").set(timestamp)