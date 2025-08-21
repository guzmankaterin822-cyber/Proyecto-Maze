import pygame
import os
import random

class Fantasma(pygame.sprite.Sprite):
    """
    Fantasma Errante: aparece en lugares aleatorios y se mueve
    usando el algoritmo de Floyd (camino más corto entre todos los pares).
    """
    def __init__(self, x, y, tile_size=30, x_offset=0, y_offset=0):
        super().__init__()
        self.x, self.y = x, y
        self.tile_size = tile_size
        self.x_offset = x_offset
        self.y_offset = y_offset
        try:
            script_dir = os.path.dirname(__file__)
            image_path = os.path.join(script_dir, '..', 'assets', 'enemy.png.png')
            original_image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(original_image, (tile_size, tile_size))
        except pygame.error:
            print("No se pudo cargar imagen de Fantasma. Usando cuadrado morado.")
            self.image = pygame.Surface((tile_size, tile_size))
            self.image.fill((150, 0, 200))

        self.rect = self.image.get_rect(topleft=(self.x * tile_size, self.y * tile_size))
        self.target = None
        self.path = []

    def floyd(self, graph):
        """
        Precalcula todas las distancias y caminos (algoritmo de Floyd-Warshall).
        graph: diccionario {nodo: [vecinos]}
        """
        nodes = list(graph.keys())
        dist = {i: {j: float('inf') for j in nodes} for i in nodes}
        next_node = {i: {j: None for j in nodes} for i in nodes}

        for i in nodes:
            dist[i][i] = 0
            for j in graph[i]:
                dist[i][j] = 1
                next_node[i][j] = j

        for k in nodes:
            for i in nodes:
                for j in nodes:
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_node[i][j] = next_node[i][k]

        return dist, next_node

    def get_path(self, start, end, next_node):
        """Reconstruye un camino usando la tabla de Floyd."""
        if next_node[start][end] is None:
            return []
        path = [start]
        while start != end:
            start = next_node[start][end]
            path.append(start)
        return path

    def update_movement(self, maze_graph, player_pos):
        """El fantasma elige un nuevo destino aleatorio o va hacia el jugador a veces."""
        if not self.path:
            # 50%: se mueve hacia jugador, 50% hacia random
            if random.random() < 0.5:
                self.target = player_pos
            else:
                self.target = random.choice(list(maze_graph.keys()))

            _, next_node = self.floyd(maze_graph)
            self.path = self.get_path((self.x, self.y), self.target, next_node)

        if self.path:
            next_x, next_y = self.path.pop(0)
            self.x, self.y = next_x, next_y
            self.rect.topleft = (self.x * self.tile_size, self.y * self.tile_size)
