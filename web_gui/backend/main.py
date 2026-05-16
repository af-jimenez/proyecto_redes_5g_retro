from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from docker_control import docker_manager
from subscriber_api import SubscriberApi

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api = SubscriberApi()

@app.post("/api/network/start")
def start_network():
    docker_manager.start_network()
    return {"status": "starting"}

@app.post("/api/network/stop")
def stop_network():
    docker_manager.stop_network()
    return {"status": "stopping"}

@app.get("/api/network/status")
def get_network_status():
    return docker_manager.get_status()

@app.get("/api/network/logs")
def get_network_logs():
    return {"logs": docker_manager.get_logs()}

@app.get("/api/network/config")
def get_network_config():
    config = {}
    try:
        with open("/home/andres/docker_open5gs/.env", "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "=" in line:
                        key, val = line.split("=", 1)
                        config[key.strip()] = val.strip()
    except Exception as e:
        pass
    return config

@app.get("/api/subscribers")
def list_subscribers():
    return api.list_subscribers()

class SubscriberPayload(BaseModel):
    imsi: str
    ki: str = "41AD3D561088759B78DEBD8220626216"
    opc: str = "8D70266747CB9F224393D9F7362481E6"

@app.post("/api/subscribers")
def add_subscriber(payload: SubscriberPayload):
    docker_manager.add_log(f"[API POST] Adding Subscriber {payload.imsi}...")
    success, msg = api.add_subscriber(payload.imsi, payload.ki, payload.opc)
    if success:
        docker_manager.add_log(f"[API POST] Subscriber {payload.imsi} added successfully.")
        return {"status": "success", "msg": msg}
    else:
        docker_manager.add_log(f"[API POST ERROR]")
        for line in msg.split('\n'):
            docker_manager.add_log(line)
        raise HTTPException(status_code=400, detail=msg)

@app.delete("/api/subscribers/{imsi}")
def delete_subscriber(imsi: str):
    docker_manager.add_log(f"[API DELETE] Removing Subscriber {imsi}...")
    success, msg = api.delete_subscriber(imsi)
    if success:
        docker_manager.add_log(f"[API DELETE] Subscriber {imsi} removed successfully.")
        return {"status": "success", "msg": msg}
    else:
        docker_manager.add_log(f"[API DELETE ERROR]")
        for line in msg.split('\n'):
            docker_manager.add_log(line)
        raise HTTPException(status_code=400, detail=msg)
