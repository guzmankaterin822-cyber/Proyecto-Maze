import pygame
import os
from collections import deque
import random

class Centinela(pygame.sprite.Sprite):
    """
    Centinela Sombrío: patrulla dinámicamente un camino fijo en el laberinto.
    """
    def __init__(self, x, y, tile_size=30, x_offset=0, y_offset=0, graph=None, path=None):
        super().__init__()
        self.x, self.y = x, y
        self.tile_size = tile_size
        self.x_offset = x_offset
        self.y_offset = y_offset

        # Cargar sprite
        try:
            script_dir = os.path.dirname(__file__)
            image_path = os.path.join(script_dir, '..', 'assets', 'centinela.png')
            original_image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(original_image, (tile_size, tile_size))
        except pygame.error:
            print("No se pudo cargar imagen de Centinela. Usando cuadrado rojo.")
            self.image = pygame.Surface((tile_size, tile_size))
            self.image.fill((200, 0, 0))

        self.rect = self.image.get_rect(
            topleft=(self.x_offset + self.x * tile_size, self.y_offset + self.y * tile_size)
        )

        # Si no hay ruta, generar una automáticamente con el grafo
        if path is None and graph:
            self.route = deque(self._generate_path(graph))
        else:
            self.route = deque(path or [(x, y)])  # fallback: se queda quieto

    def _generate_path(self, graph):
        """Genera un camino aleatorio dentro del laberinto usando BFS."""
        start = (self.x, self.y)
        goal = random.choice(list(graph.keys()))

        queue = deque([(start, [start])])
        visited = {start}

        while queue:
            current, path = queue.popleft()
            if current == goal:
                return path
            for neighbor in graph.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        return [start]

    def update_movement(self):
        """El centinela sigue su ruta en ciclo (FIFO)."""
        if self.route:
            next_pos = self.route.popleft()
            self.x, self.y = next_pos
            self.rect.topleft = (
                self.x_offset + self.x * self.tile_size,
                self.y_offset + self.y * self.tile_size
            )
            self.route.append(next_pos)  # vuelve al final de la cola
