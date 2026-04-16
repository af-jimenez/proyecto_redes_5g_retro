import pygame
import requests
import json

class SubscriberApi:
    def __init__(self):
        self.base_url = "http://localhost:9999/api/db/Subscriber"
        self.auth = ("admin", "1423")
        self.session = requests.Session()
        self.session.auth = self.auth

    def list_subscribers(self):
        try:
            res = self.session.get(self.base_url, timeout=2)
            if res.status_code == 200:
                doc = res.json()
                # Document list handling logic varies on API version, assume straightforward array
                return doc
            return []
        except:
            return []

    def add_subscriber(self, imsi, ki, opc):
        data = {
            "imsi": imsi,
            "security": {
                "k": ki,
                "opc": opc,
                "amf": "8000"
            },
            "slice": [
                {
                    "sst": 1,
                    "default_indicator": True,
                    "session": [
                        {"name": "internet", "type": 3}
                    ]
                }
            ]
        }
        try:
            res = self.session.post(self.base_url, json=data, timeout=2)
            return res.status_code in [200, 201]
        except:
            return False

    def delete_subscriber(self, imsi):
        try:
            res = self.session.delete(f"{self.base_url}/{imsi}", timeout=2)
            return res.status_code == 200
        except:
            return False
