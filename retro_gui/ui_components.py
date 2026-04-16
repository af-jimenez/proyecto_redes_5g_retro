import pygame
from subscriber_api import SubscriberApi

class TerminalUI:
    def __init__(self, rect, font):
        self.rect = rect
        self.font = font
        self.lines = []
        self.max_lines = rect.height // font.get_linesize()
        self.char_queue = []
        self.current_typing_line = ""

    def add_line(self, text):
        for sub_line in text.split('\n'):
            for char in sub_line:
                self.char_queue.append(char)
            self.char_queue.append('\n')

    def draw(self, surface):
        pygame.draw.rect(surface, (10, 30, 10), self.rect)
        pygame.draw.rect(surface, (50, 150, 50), self.rect, 2)
        
        # Typewriter effect speed: 5 chars per frame
        for _ in range(5):
            if self.char_queue:
                c = self.char_queue.pop(0)
                if c == '\n':
                    self.lines.append(self.current_typing_line)
                    self.current_typing_line = ""
                    if len(self.lines) >= self.max_lines:
                        self.lines.pop(0)
                else:
                    self.current_typing_line += c
            else:
                break

        y = self.rect.y + 5
        for line in self.lines:
            text_surf = self.font.render(line, True, (0, 255, 0))
            surface.blit(text_surf, (self.rect.x + 5, y))
            y += self.font.get_linesize()
            
        if self.current_typing_line or self.char_queue:
            text_surf = self.font.render(self.current_typing_line + "_", True, (0, 255, 0))
            surface.blit(text_surf, (self.rect.x + 5, y))

class ControlsPanel:
    def __init__(self, rect, font):
        self.rect = rect
        self.font = font
        self.network_active = False
        
        self.btn_power_rect = pygame.Rect(rect.x + 20, rect.y + 20, 100, 40)
        self.btn_add_sub_rect = pygame.Rect(rect.x + 20, rect.y + 80, 150, 30)
        self.btn_lst_sub_rect = pygame.Rect(rect.x + 20, rect.y + 120, 150, 30)
        self.btn_toggle_view_rect = pygame.Rect(rect.x + 20, rect.y + 160, 150, 30)
        
        self.api = SubscriberApi()
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_power_rect.collidepoint(event.pos):
                self.network_active = not self.network_active
                return "TOGGLE_POWER"
            if self.btn_add_sub_rect.collidepoint(event.pos):
                res = self.api.add_subscriber("001010000010002", "465B5CE8B199B49FAA5F0A2EE238A6BC", "E8ED289DEBA952E4283B54E88E6183CA")
                return f"ADD_SUB: {'SUCCESS' if res else 'FAIL'}"
            if self.btn_lst_sub_rect.collidepoint(event.pos):
                res = self.api.list_subscribers()
                import json
                return "LST_SUB:" + json.dumps(res, indent=2)
            if self.btn_toggle_view_rect.collidepoint(event.pos):
                return "TOGGLE_VIEW"
                
        return None

    def draw(self, surface):
        pygame.draw.rect(surface, (50, 30, 20), self.rect) 
        pygame.draw.rect(surface, (30, 15, 10), self.rect, 5)
        
        btn_color = (200, 50, 50) if not self.network_active else (50, 200, 50)
        pygame.draw.rect(surface, btn_color, self.btn_power_rect)
        pygame.draw.rect(surface, (200, 200, 200), self.btn_power_rect, 2)
        text = self.font.render("ON/OFF", True, (0, 0, 0))
        surface.blit(text, (self.btn_power_rect.x + 10, self.btn_power_rect.y + 10))

        led_color = (0, 255, 0) if self.network_active else (255, 0, 0)
        pygame.draw.circle(surface, led_color, (self.rect.x + 150, self.rect.y + 40), 15)
        pygame.draw.circle(surface, (50, 50, 50), (self.rect.x + 150, self.rect.y + 40), 15, 2)

        # Draw secondary buttons
        pygame.draw.rect(surface, (100, 100, 100), self.btn_add_sub_rect)
        pygame.draw.rect(surface, (100, 100, 100), self.btn_lst_sub_rect)
        pygame.draw.rect(surface, (100, 100, 100), self.btn_toggle_view_rect)
        
        t1 = self.font.render("Add Subscriber", True, (0, 0, 0))
        surface.blit(t1, (self.btn_add_sub_rect.x + 5, self.btn_add_sub_rect.y + 5))
        
        t2 = self.font.render("List Subscribers", True, (0, 0, 0))
        surface.blit(t2, (self.btn_lst_sub_rect.x + 5, self.btn_lst_sub_rect.y + 5))

        t3 = self.font.render("TOGGLE VIEW", True, (0, 0, 0))
        surface.blit(t3, (self.btn_toggle_view_rect.x + 5, self.btn_toggle_view_rect.y + 5))
        
        # Keyboard Deco
        kb_rect = pygame.Rect(self.rect.x + 20, self.rect.y + 200, self.rect.width - 40, 150)
        pygame.draw.rect(surface, (10, 10, 10), kb_rect)
        pygame.draw.rect(surface, (100, 100, 100), kb_rect, 2)
        decot = self.font.render("[ Q W E R T Y ]", True, (80, 80, 80))
        surface.blit(decot, (kb_rect.x + 10, kb_rect.y + 10))
