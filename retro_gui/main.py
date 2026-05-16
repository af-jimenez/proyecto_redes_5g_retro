import pygame
import sys
import queue
from crt_effects import CRTEffects
from ui_components import TerminalUI, ControlsPanel
from docker_control import DockerControl, DockerStatusCollector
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
    status_collector = DockerStatusCollector()
    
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
                if controls.input_rect.collidepoint(event.pos):
                    controls.input_active = True
                else:
                    controls.input_active = False

                # 1. ON/OFF BUTTON
                if controls.btn_power_rect.collidepoint(event.pos):
                    controls.network_active = not controls.network_active
                    if controls.network_active:
                        docker.start_network()
                        status_collector.start()
                        view_mode = 'terminal'
                    else:
                        docker.stop_network()
                        status_collector.stop()
                        view_mode = 'terminal'
                
                # 2. TOGGLE VIEW BUTTON
                elif controls.btn_toggle_view_rect.collidepoint(event.pos):
                    view_mode = 'graph' if view_mode == 'terminal' else 'terminal'
                
                # 3. LIST SUBSCRIBERS BUTTON
                elif controls.btn_lst_sub_rect.collidepoint(event.pos):
                    def fetch_list():
                        import json
                        import os
                        res = controls.api.list_subscribers()
                        
                        # Guardar el volcado original
                        dump_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'subscribers_dump.json')
                        try:
                            with open(dump_path, 'w') as f:
                                json.dump(res, f, indent=2)
                        except Exception as e:
                            docker.log_queue.put(f"[API GET ERROR] Cannot save dump: {e}")
                            
                        docker.log_queue.put("[API GET] List Subscribers:")
                        
                        # Extraer y formatear la salida en GUI
                        if isinstance(res, list) and len(res) > 0:
                            for sub in res:
                                imsi = sub.get('imsi', 'UNKNOWN')
                                docker.log_queue.put(f"[+] IMSI: {imsi} | Status: Registrado")
                        else:
                            docker.log_queue.put("[!] Lista de suscriptores vacía o error en API.")
                            
                        docker.log_queue.put("[INFO] Detalles completos exportados a subscribers_dump.json.")
                    import threading
                    threading.Thread(target=fetch_list, daemon=True).start()

                # 4. ADD SUBSCRIBER BUTTON
                elif controls.btn_add_sub_rect.collidepoint(event.pos):
                    imsi = controls.input_text if controls.input_text else "001010000010001"
                    def add_sub():
                        ki = "41AD3D561088759B78DEBD8220626216"
                        opc = "8D70266747CB9F224393D9F7362481E6"
                        docker.log_queue.put(f"[API POST] Adding Subscriber {imsi}...")
                        success, msg = controls.api.add_subscriber(imsi, ki, opc)
                        if success:
                            docker.log_queue.put(f"[API POST] Subscriber {imsi} added successfully.")
                        else:
                            docker.log_queue.put(f"[API POST ERROR]")
                            # Enqueue error messages line by line
                            for line in msg.split("\n"):
                                docker.log_queue.put(line)
                    import threading
                    threading.Thread(target=add_sub, daemon=True).start()

                # 5. DELETE SUBSCRIBER BUTTON
                elif controls.btn_del_sub_rect.collidepoint(event.pos):
                    imsi = controls.input_text if controls.input_text else "001010000010001"
                    def del_sub():
                        docker.log_queue.put(f"[API DELETE] Removing Subscriber {imsi}...")
                        success, msg = controls.api.delete_subscriber(imsi)
                        if success:
                            docker.log_queue.put(f"[API DELETE] Subscriber {imsi} removed successfully.")
                        else:
                            docker.log_queue.put(f"[API DELETE ERROR]")
                            # Enqueue error messages line by line
                            for line in msg.split("\n"):
                                docker.log_queue.put(line)
                    import threading
                    threading.Thread(target=del_sub, daemon=True).start()

            elif event.type == pygame.KEYDOWN:
                if controls.input_active:
                    if event.key == pygame.K_BACKSPACE:
                        controls.input_text = controls.input_text[:-1]
                    elif event.unicode.isprintable():
                        controls.input_text += event.unicode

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
                    success, msg = api.add_subscriber(imsi, ki, opc)
                    
                    if success:
                        term.add_line(f"[AUTO-PROVISIONING] Subscriber {imsi} injected successfully via REST API.")
                    else:
                        term.add_line(f"[AUTO-PROVISIONING ERROR]")
                        for line in msg.split('\n'):
                            term.add_line(line)
                    
                    view_mode = 'graph'
                    continue

                term.add_line(msg)
        except queue.Empty:
            pass

        screen.fill((40, 20, 10)) # Wood background
        
        # Render left panel
        if view_mode == 'graph' and controls.network_active:
            current_status = status_collector.get_status()
            graph.draw(screen, current_status)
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
