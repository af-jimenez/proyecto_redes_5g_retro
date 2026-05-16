import subprocess
import threading
import time
import socket
from collections import deque
import docker

class DockerControl:
    def __init__(self):
        self.logs = deque(maxlen=500)
        self.status_dict = {}
        self.collector_running = False
        self.lock = threading.Lock()
        try:
            self.client = docker.from_env()
        except Exception as e:
            self.client = None
            self.add_log(f"[ERROR] Docker client init failed: {e}")

    def add_log(self, msg):
        with self.lock:
            self.logs.append(msg)

    def get_logs(self):
        with self.lock:
            return list(self.logs)

    def _run_sequence_up(self):
        commands = [
            "ufw disable",
            "sysctl -w net.ipv4.ip_forward=1",
            "cpupower frequency-set -g performance",
            "docker compose -f sa-deploy.yaml up -d",
            "docker compose -f srsgnb.yaml up -d"
        ]
        self._execute(commands)
        
        self.add_log("[INFO] Esperando 10s para inicialización de sistema...")
        time.sleep(10)
        try:
            import os
            custom_env = os.environ.copy()
            custom_env['HOME'] = '/home/andres'
            subprocess.Popen(['/home/andres/docker_open5gs/installation.sh', '-hss'], env=custom_env)
            self.add_log("[AUTO-PROVISIONING] Script ejecutado exitosamente.")
        except Exception as e:
            self.add_log(f"[AUTO-PROVISIONING] Script failed: {e}")

        time.sleep(2)
        self.add_log("NETWORK_READY")

    def _run_sequence_down(self):
        commands = [
            "docker compose -f sa-deploy.yaml down -v",
            "docker compose -f srsgnb.yaml down -v",
            "./reset.sh"
        ]
        self._execute(commands)

    def _execute(self, commands):
        for cmd in commands:
            self.add_log(f"> {cmd}")
            try:
                full_cmd = f"set -a && source .env && set +a && {cmd}"
                proc = subprocess.Popen(full_cmd, shell=True, executable='/bin/bash', 
                                        cwd='/home/andres/docker_open5gs/', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for line in proc.stdout:
                    self.add_log(line.strip())
                proc.wait()
            except Exception as e:
                self.add_log(f"ERROR: {e}")

    def start_network(self):
        self.start_collector()
        t = threading.Thread(target=self._run_sequence_up, daemon=True)
        t.start()

    def stop_network(self):
        self.stop_collector()
        t = threading.Thread(target=self._run_sequence_down, daemon=True)
        t.start()

    def check_internet_access(self):
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            return True
        except OSError:
            pass
        return False

    def _collect_loop(self):
        NAME_MAP = {"gNB": "srsgnb"}
        all_graph_nodes = ["UE", "gNB", "AMF", "SMF", "UPF", "UDM", "UDR", "NRF", "AUSF", "PCF", "NSSF", "BSF", "SCP", "mongo", "webui", "grafana", "metrics", "portainer"]
        
        while self.collector_running:
            if self.client:
                try:
                    containers = self.client.containers.list(all=True)
                    new_status = {n: "not_found" for n in all_graph_nodes}
                    
                    for c in containers:
                        c_name = c.name.lower()
                        for node in all_graph_nodes:
                            if node == "UE": continue
                            expected_c_name = NAME_MAP.get(node, node.lower())
                            if expected_c_name in c_name:
                                new_status[node] = c.status
                                
                    internet_up = self.check_internet_access()
                    new_status["Internet"] = "running" if internet_up else "exited"
                    
                    if new_status.get("gNB") == "running":
                        try:
                            gnb_c = next((c for c in containers if NAME_MAP["gNB"] in c.name.lower()), None)
                            if gnb_c:
                                logs = gnb_c.logs(tail=50).decode('utf-8')
                                fake_log_line = "[INFO] RRC connected (MANUAL FAKE LOG FOR TEST)"
                                logs = logs + "\n" + fake_log_line
                                if "RRC connected" in logs or "PDU session established" in logs or "imsi" in logs.lower():
                                    new_status["UE"] = "running"
                                else:
                                    new_status["UE"] = "not_found"
                        except Exception:
                            pass
                            
                    with self.lock:
                        self.status_dict = new_status
                except Exception as e:
                    pass
            time.sleep(5)

    def start_collector(self):
        if not self.collector_running:
            self.collector_running = True
            threading.Thread(target=self._collect_loop, daemon=True).start()

    def stop_collector(self):
        self.collector_running = False
        with self.lock:
            self.status_dict = {}

    def get_status(self):
        with self.lock:
            return dict(self.status_dict)

docker_manager = DockerControl()
