import pygame
import sys
import queue
from crt_effects import CRTEffects
from ui_components import TerminalUI, ControlsPanel
from docker_control import DockerControl
from network_graph import ArchitectureGraph

def main():
    pygame.init()
    WIDTH, HEIGHT = 1000, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("5G Retro TV GUI")
    
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Courier", 14, bold=True)
    
    crt = CRTEffects(WIDTH, HEIGHT)
    docker = DockerControl()
    
    left_rect = pygame.Rect(20, 20, int(WIDTH * 0.6) - 30, HEIGHT - 40)
    right_rect = pygame.Rect(int(WIDTH * 0.6) + 10, 20, int(WIDTH * 0.4) - 30, HEIGHT - 40)
    
    term = TerminalUI(left_rect, font)
    graph = ArchitectureGraph(left_rect, font)
    controls = ControlsPanel(right_rect, font)
    
    view_mode = 'terminal'

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # 1. ON/OFF BUTTON
                if controls.btn_power_rect.collidepoint(event.pos):
                    controls.network_active = not controls.network_active
                    if controls.network_active:
                        docker.start_network()
                        view_mode = 'terminal'
                    else:
                        docker.stop_network()
                        view_mode = 'terminal'
                
                # 2. TOGGLE VIEW BUTTON
                elif controls.btn_toggle_view_rect.collidepoint(event.pos):
                    view_mode = 'graph' if view_mode == 'terminal' else 'terminal'
                
                # 3. LIST SUBSCRIBERS BUTTON
                elif controls.btn_lst_sub_rect.collidepoint(event.pos):
                    def fetch_list():
                        import json
                        res = controls.api.list_subscribers()
                        json_str = json.dumps(res, indent=2)
                        docker.log_queue.put("[API GET] List Subscribers:")
                        for line in json_str.split('\n'):
                            docker.log_queue.put(line)
                    import threading
                    threading.Thread(target=fetch_list, daemon=True).start()

                # 4. ADD SUBSCRIBER BUTTON
                elif controls.btn_add_sub_rect.collidepoint(event.pos):
                    import subprocess
                    import os
                    docker.log_queue.put("[MANUAL] Forzando carga de suscriptores con script bash...")
                    custom_env = os.environ.copy()
                    custom_env['HOME'] = '/home/andres'
                    subprocess.Popen(['/home/andres/docker_open5gs/installation.sh', '-hss'], env=custom_env)

        # Process log queue
        try:
            while True:
                msg = docker.log_queue.get_nowait()
                
                if msg == "NETWORK_READY":
                    from subscriber_api import SubscriberApi
                    api = SubscriberApi()
                    imsi = "001010000010001"
                    ki = "41AD3D561088759B78DEBD8220626216"
                    opc = "8D70266747CB9F224393D9F7362481E6"
                    
                    term.add_line("[AUTO-PROVISIONING] Injecting test subscriber...")
                    success = api.add_subscriber(imsi, ki, opc)
                    
                    if success:
                        term.add_line(f"[AUTO-PROVISIONING] Subscriber {imsi} injected successfully via REST API.")
                    else:
                        term.add_line(f"[AUTO-PROVISIONING] Failed to inject Subscriber {imsi}.")
                    
                    view_mode = 'graph'
                    continue

                term.add_line(msg)
        except queue.Empty:
            pass

        screen.fill((40, 20, 10)) # Wood background
        
        # Render left panel
        if view_mode == 'graph' and controls.network_active:
            graph.draw(screen)
        else:
            term.draw(screen)
            
        # Render right panel
        controls.draw(screen)
        
        # Apply post processing
        crt.apply(screen)
        
        pygame.display.flip()
        clock.tick(60)

    # Any lingering thread will exit because we marked them daemon=True
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
