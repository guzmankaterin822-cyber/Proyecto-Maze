import pygame
import random
import heapq
import os

class Acechador(pygame.sprite.Sprite):
    """
    Enemigo que persigue al jugador usando Dijkstra.
    Se mueve aleatoriamente si el jugador no está en su radio de detección.
    """
    def __init__(self, x, y, tile_size, x_offset, y_offset, detection_radius=5):
        """
        Constructor de Acechador.
        
        Args:
            x (int): Posición X en la matriz del laberinto.
            y (int): Posición Y en la matriz del laberinto.
            tile_size (int): Tamaño de un 'azulejo' en píxeles.
            x_offset (int): Offset en X para centrar el laberinto.
            y_offset (int): Offset en Y para centrar el laberinto.
            detection_radius (int): Radio de detección del jugador.
        """
        super().__init__()
        self.x = x
        self.y = y
        self.tile_size = tile_size
        self.detection_radius = detection_radius
        self.x_offset = x_offset
        self.y_offset = y_offset
        self.step_counter = 0  # Control de velocidad

        # Carga de imagen
        try:
            script_dir = os.path.dirname(__file__)
            image_path = os.path.join(script_dir, '..', 'assets', 'enemy.png.png')
            img = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(img, (tile_size, tile_size))
        except pygame.error:
            self.image = pygame.Surface((tile_size, tile_size))
            self.image.fill((0, 0, 255))  # Azul por defecto

        self.rect = self.image.get_rect()
        # Se añaden los offsets al cálculo de la posición para centrar el sprite
        self.rect.topleft = (self.x * tile_size + x_offset, self.y * tile_size + y_offset)

        self.path = []  # Ruta calculada por Dijkstra
        self.player_detected = False

    def dijkstra(self, graph, start, end):
        distances = {node: float('inf') for node in graph}
        distances[start] = 0
        previous_nodes = {node: None for node in graph}
        pq = [(0, start)]

        while pq:
            current_distance, current_node = heapq.heappop(pq)
            if current_distance > distances[current_node]:
                continue
            if current_node == end:
                break
            for neighbor in graph.get(current_node, []):
                dist = current_distance + 1
                if dist < distances[neighbor]:
                    distances[neighbor] = dist
                    previous_nodes[neighbor] = current_node
                    heapq.heappush(pq, (dist, neighbor))

        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous_nodes.get(current)
        if path and path[-1] == start:
            return path[::-1]
        return []

    def update_movement(self, player, maze_graph):
        """
        Decide si patrulla o persigue al jugador.
        Se mueve solo cada 2 pasos para reducir velocidad.
        """
        self.step_counter = (self.step_counter + 1) % 2
        if self.step_counter != 0:
            return  # Salta este frame para moverse más lento

        enemy_pos = (self.x, self.y)
        player_pos = (player.x, player.y)
        distance_to_player = abs(self.x - player.x) + abs(self.y - player.y)

        if distance_to_player <= self.detection_radius:
            self.player_detected = True
            if not self.path or self.path[-1] != player_pos:
                self.path = self.dijkstra(maze_graph, enemy_pos, player_pos)

            if len(self.path) > 2:
                # Evita moverse a la casilla del jugador
                next_x, next_y = self.path[1]
                self.x, self.y = next_x, next_y
                # CORRECCIÓN: Se añaden los offsets para centrar el sprite visualmente
                self.rect.topleft = (self.x * self.tile_size + self.x_offset, self.y * self.tile_size + self.y_offset)
                self.path.pop(0)
        else:
            self.player_detected = False
            self.path = []
            self.move_randomly(maze_graph)

    def move_randomly(self, maze_graph):
        neighbors = maze_graph.get((self.x, self.y), [])
        if neighbors:
            next_x, next_y = random.choice(neighbors)
            self.x, self.y = next_x, next_y
            # CORRECCIÓN: Se añaden los offsets para centrar el sprite visualmente
            self.rect.topleft = (self.x * self.tile_size + self.x_offset, self.y * self.tile_size + self.y_offset)
