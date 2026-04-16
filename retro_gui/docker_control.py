import subprocess
import threading
import queue
import time

class DockerControl:
    def __init__(self):
        self.log_queue = queue.Queue()

    def _run_sequence_up(self):
        commands = [
            "ufw disable",
            "sysctl -w net.ipv4.ip_forward=1",
            "cpupower frequency-set -g performance",
            "docker compose -f sa-deploy.yaml up -d",
            "docker compose -f srsgnb.yaml up -d"
        ]
        self._execute(commands)
        
        import requests
        self.log_queue.put("[POLLING] Waiting for WebUI & DB (http://localhost:9999)...")
        while True:
            try:
                res = requests.get("http://localhost:9999", timeout=2)
                break
            except requests.exceptions.RequestException:
                time.sleep(2)
        
        self.log_queue.put("[INFO] Core 5G detectado. Esperando 10s para inicialización de DB...")
        time.sleep(10)
        try:
            import os
            custom_env = os.environ.copy()
            custom_env['HOME'] = '/home/andres'
            subprocess.run(['/home/andres/docker_open5gs/installation.sh', '-hss'], env=custom_env)
            self.log_queue.put("[AUTO-PROVISIONING] Script ejecutado exitosamente.")
        except Exception as e:
            self.log_queue.put(f"[AUTO-PROVISIONING] Script failed: {e}")

        time.sleep(2)
        self.log_queue.put("NETWORK_READY")

    def _run_sequence_down(self):
        commands = [
            "docker compose -f sa-deploy.yaml down -v",
            "docker compose -f srsgnb.yaml down -v",
            "./reset.sh"
        ]
        self._execute(commands)

    def _execute(self, commands):
        for cmd in commands:
            self.log_queue.put(f"> {cmd}")
            try:
                full_cmd = f"set -a && source .env && set +a && {cmd}"
                proc = subprocess.Popen(full_cmd, shell=True, executable='/bin/bash', 
                                        cwd='/home/andres/docker_open5gs/', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for line in proc.stdout:
                    self.log_queue.put(line.strip())
                proc.wait()
            except Exception as e:
                self.log_queue.put(f"ERROR: {e}")

    def start_network(self):
        t = threading.Thread(target=self._run_sequence_up, daemon=True)
        t.start()

    def stop_network(self):
        t = threading.Thread(target=self._run_sequence_down, daemon=True)
        t.start()
