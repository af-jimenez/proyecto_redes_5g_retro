import pygame
import math
import random

class CRTEffects:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.scanline_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        self._create_scanlines()

    def _create_scanlines(self):
        for y in range(0, self.height, 3):
            pygame.draw.line(self.scanline_surface, (0, 0, 0, 100), (0, y), (self.width, y), 1)

    def apply(self, surface):
        # Apply static scanlines
        surface.blit(self.scanline_surface, (0, 0))
        
        # Apply random screen flicker (dimmer effect)
        if random.random() < 0.05:
            flicker_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            flicker_surf.fill((0, 0, 0, random.randint(10, 30)))
            surface.blit(flicker_surf, (0, 0))
        
        return surface
