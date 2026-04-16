import networkx as nx
import pygame

class ArchitectureGraph:
    def __init__(self, rect, font):
        self.rect = rect
        self.font = font
        self.graph = nx.DiGraph()
        self._build_graph()
        self.pos = nx.spring_layout(self.graph, seed=42)
        self._normalize_positions()
        
    def _build_graph(self):
        nodes = ["UE", "gNB", "AMF", "SMF", "UPF", "UDM", "UDR", "NRF", "AUSF", "PCF", "NSSF", "BSF", "SCP", "Internet"]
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

    def _normalize_positions(self):
        min_x = min(p[0] for p in self.pos.values())
        max_x = max(p[0] for p in self.pos.values())
        min_y = min(p[1] for p in self.pos.values())
        max_y = max(p[1] for p in self.pos.values())
        
        w, h = self.rect.width - 60, self.rect.height - 60
        for node in self.pos:
            nx_x, nx_y = self.pos[node]
            new_x = self.rect.x + 30 + ((nx_x - min_x) / (max_x - min_x)) * w
            new_y = self.rect.y + 30 + ((nx_y - min_y) / (max_y - min_y)) * h
            self.pos[node] = (int(new_x), int(new_y))

    def draw(self, surface):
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
            pygame.draw.circle(surface, (0, 255, 0), (x, y), 20)
            pygame.draw.circle(surface, (0, 100, 0), (x, y), 20, 2)
            lbl = self.font.render(node, True, (0, 0, 0))
            surface.blit(lbl, (x - lbl.get_width()//2, y - lbl.get_height()//2))
