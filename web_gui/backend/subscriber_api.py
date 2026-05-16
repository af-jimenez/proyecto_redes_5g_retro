import requests
import json
import subprocess

class SubscriberApi:
    def __init__(self):
        self.base_url = "http://localhost:9999/api/db/Subscriber"
        self.login_url = "http://localhost:9999/api/auth/login"
        self.username = "admin"
        self.password = "1423"
        self.session = requests.Session()
        self.logged_in = False
        self.auth_token = None
        self.csrf_token = None

    def _login(self):
        if not self.logged_in:
            try:
                # 1. Get initial CSRF
                res = self.session.get("http://localhost:9999/api/auth/csrf", timeout=2)
                initial_csrf = res.json().get('csrfToken', '')

                # 2. Login
                res = self.session.post(self.login_url, 
                                        json={"username": self.username, "password": self.password, "_csrf": initial_csrf}, 
                                        headers={"x-csrf-token": initial_csrf}, timeout=2)
                if res.status_code == 200:
                    self.logged_in = True
                    # 3. Get Session Data => Token
                    res = self.session.get("http://localhost:9999/api/auth/session", timeout=2)
                    self.auth_token = res.json().get('authToken', '')

                    # 4. Get New CSRF token from new session
                    res = self.session.get("http://localhost:9999/api/auth/csrf", timeout=2)
                    self.csrf_token = res.json().get('csrfToken', '')
                else:
                    return False
            except Exception:
                return False
        return True

    def _fallback_add(self, imsi, ki, opc):
        try:
            res = subprocess.run(["docker", "exec", "webui", "/open5gs/misc/db/open5gs-dbctl", "--db_uri=mongodb://mongo", "add", imsi, ki, opc], capture_output=True, text=True)
            return (res.returncode == 0, f"Fallback Output: {res.stdout.strip()} {res.stderr.strip()}")
        except Exception as e:
            return (False, f"Fallback Exception: {str(e)}")

    def _fallback_delete(self, imsi):
        try:
            res = subprocess.run(["docker", "exec", "webui", "/open5gs/misc/db/open5gs-dbctl", "--db_uri=mongodb://mongo", "remove", imsi], capture_output=True, text=True)
            return (res.returncode == 0, f"Fallback Output: {res.stdout.strip()} {res.stderr.strip()}")
        except Exception as e:
            return (False, f"Fallback Exception: {str(e)}")

    def list_subscribers(self):
        if not self._login():
            try:
                res = subprocess.run(["docker", "exec", "mongo", "mongosh", "--quiet", "open5gs", "--eval", "JSON.stringify(db.subscribers.find({}, {imsi: 1, _id:0}).toArray())"], capture_output=True, text=True)
                if res.returncode == 0:
                    try:
                        return json.loads(res.stdout.strip())
                    except:
                        pass
            except Exception:
                pass
            return []
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            res = self.session.get(self.base_url, headers=headers, timeout=2)
            if res.status_code == 200:
                doc = res.json()
                return doc
            return []
        except Exception:
            return []

    def add_subscriber(self, imsi, ki, opc):
        if not self._login():
            return self._fallback_add(imsi, ki, opc)
        data = {
            "imsi": imsi,
            "subscriber_status": 0,
            "network_access_mode": 2,
            "subscribed_rau_tau_timer": 12,
            "ambr": {
                "downlink": { "value": 1, "unit": 3 },
                "uplink": { "value": 1, "unit": 3 }
            },
            "security": {
                "k": ki,
                "amf": "8000",
                "op": None,
                "opc": opc
            },
            "slice": [{
                "sst": 1,
                "default_indicator": True,
                "session": [{
                    "name": "internet",
                    "type": 3,
                    "pcc_rule": [],
                    "ambr": {
                        "downlink": { "value": 1, "unit": 3 },
                        "uplink": { "value": 1, "unit": 3 }
                    },
                    "qos": {
                        "index": 9,
                        "arp": { "priority_level": 8, "pre_emption_capability": 1, "pre_emption_vulnerability": 1 }
                    }
                }]
            }]
        }
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}", "x-csrf-token": self.csrf_token}
            res = self.session.post(self.base_url, json=data, headers=headers, timeout=2)
            if res.status_code in [200, 201]:
                return (True, f"Success POST. Status code {res.status_code}")
            return (False, f"Failed POST to {self.base_url}: {res.status_code} - {res.text}")
        except Exception as e:
            return (False, f"Exception POST: {str(e)}")

    def delete_subscriber(self, imsi):
        if not self._login():
            return self._fallback_delete(imsi)
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}", "x-csrf-token": self.csrf_token}
            res = self.session.delete(f"{self.base_url}/{imsi}", headers=headers, timeout=2)
            if res.status_code in [200, 204]:
                return (True, f"Success DELETE. Status code {res.status_code}")
            return (False, f"Failed DELETE to {self.base_url}/{imsi}: {res.status_code} - {res.text}")
        except Exception as e:
            return (False, f"Exception DELETE: {str(e)}")
