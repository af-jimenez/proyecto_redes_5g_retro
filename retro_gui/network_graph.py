import networkx as nx
import pygame

class ArchitectureGraph:
    def __init__(self, rect, font):
        self.rect = rect
        self.font = font
        self.graph = nx.DiGraph()
        self._build_graph()
        self.raw_pos = {
            "UE": (0.05, 0.5),
            "gNB": (0.2, 0.5),
            "UPF": (0.4, 0.8),
            "AMF": (0.4, 0.3),
            "SMF": (0.6, 0.6),
            "AUSF": (0.6, 0.2),
            "UDM": (0.6, 0.4),
            "NSSF": (0.4, 0.1),
            "PCF": (0.8, 0.6),
            "NRF": (0.5, 0.1),
            "UDR": (0.8, 0.4),
            "Internet": (0.8, 0.8),
            "BSF": (0.2, 0.2),
            "SCP": (0.2, 0.8),
            "mongo": (0.95, 0.2),
            "webui": (0.95, 0.35),
            "grafana": (0.95, 0.5),
            "metrics": (0.95, 0.65),
            "portainer": (0.95, 0.8)
        }
        self.pos = {}
        self._calculate_positions()
        
    def _calculate_positions(self):
        w, h = self.rect.width - 60, self.rect.height - 60
        for node, (rx, ry) in self.raw_pos.items():
            self.pos[node] = (int(self.rect.x + 30 + rx * w), int(self.rect.y + 30 + ry * h))

    def _build_graph(self):
        nodes = ["UE", "gNB", "AMF", "SMF", "UPF", "UDM", "UDR", "NRF", "AUSF", "PCF", "NSSF", "BSF", "SCP", "Internet", "mongo", "webui", "grafana", "metrics", "portainer"]
        self.graph.add_nodes_from(nodes)
        
        edges = [
            ("UE", "gNB", "Uu"),
            ("gNB", "AMF", "N2"),
            ("gNB", "UPF", "N3"),
            ("AMF", "SMF", "N11"),
            ("AMF", "AUSF", "N12"),
            ("AMF", "UDM", "N8"),
            ("AMF", "NSSF", "N22"),
            ("SMF", "UPF", "N4"),
            ("SMF", "UDM", "N10"),
            ("SMF", "PCF", "N7"),
            ("UPF", "Internet", "N6"),
            ("UDM", "UDR", "N21"),
            ("PCF", "UDR", "N36"),
        ]
        self.graph.add_edges_from((u, v, {'label': l}) for u, v, l in edges)

    def draw(self, surface, status_dict=None):
        if status_dict is None:
            status_dict = {}
            
        pygame.draw.rect(surface, (10, 30, 10), self.rect)
        pygame.draw.rect(surface, (50, 150, 50), self.rect, 2)
        
        for u, v, data in self.graph.edges(data=True):
            p1, p2 = self.pos[u], self.pos[v]
            pygame.draw.line(surface, (0, 100, 0), p1, p2, 2)
            lx, ly = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
            lbl = self.font.render(data['label'], True, (0, 200, 0))
            surface.blit(lbl, (lx, ly))
            
        for node in self.graph.nodes():
            x, y = self.pos[node]
            status = status_dict.get(node, "not_found")
            
            if status == "running":
                fill_color = (0, 255, 0)
                border_color = (0, 100, 0)
                text_color = (0, 0, 0)
            elif status == "exited" or status == "down":
                fill_color = (255, 0, 0)
                border_color = (150, 0, 0)
                text_color = (0, 0, 0)
            else:
                fill_color = (50, 50, 50)
                border_color = (30, 30, 30)
                text_color = (150, 150, 150)
                
            pygame.draw.circle(surface, fill_color, (x, y), 20)
            pygame.draw.circle(surface, border_color, (x, y), 20, 2)
            lbl = self.font.render(node, True, text_color)
            surface.blit(lbl, (x - lbl.get_width()//2, y - lbl.get_height()//2))
