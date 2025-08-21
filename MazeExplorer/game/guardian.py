import pygame
import os
import math

class Guardian(pygame.sprite.Sprite):
    """
    Guardián de Ruinas: permanece estático en una reliquia.
    Si el jugador entra en su radio de detección, lo persigue.
    """
    def __init__(self, x, y, tile_size=30, x_offset=0, y_offset=0, detection_radius=5):
        super().__init__()
        self.x, self.y = x, y
        self.tile_size = tile_size
        self.x_offset = x_offset
        self.y_offset = y_offset
        self.detection_radius = detection_radius  

        try:
            script_dir = os.path.dirname(__file__)
            image_path = os.path.join(script_dir, '..', 'assets', 'acechador.png')
            original_image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(original_image, (tile_size, tile_size))
        except pygame.error:
            print("No se pudo cargar imagen de Guardián. Usando cuadrado gris.")
            self.image = pygame.Surface((tile_size, tile_size))
            self.image.fill((100, 100, 100))

        self.rect = self.image.get_rect(topleft=(self.x * tile_size, self.y * tile_size))
        self.chasing = False

    def distance_to_player(self, player_pos):
        """Distancia euclidiana al jugador (en casillas)."""
        return math.dist((self.x, self.y), player_pos)

    def update_movement(self, maze_graph, player_pos):
        """
        Si el jugador está cerca, lo persigue con pasos directos.
        """
        if self.distance_to_player(player_pos) <= self.detection_radius:
            self.chasing = True

        if self.chasing:
            px, py = player_pos
            # Movimiento básico hacia jugador (sin pathfinding todavía)
            if px > self.x:
                self.x += 1
            elif px < self.x:
                self.x -= 1
            if py > self.y:
                self.y += 1
            elif py < self.y:
                self.y -= 1

            self.rect.topleft = (self.x * self.tile_size, self.y * self.tile_size)
