import pygame
import os

class Player(pygame.sprite.Sprite):
    """
    Clase que representa al jugador.
    """
    def __init__(self, start_x, start_y, matriz=None, tile_size=32, x_offset=0, y_offset=0):
        """
        Constructor de Player.

        Args:
            start_x (int): Posición X inicial en la matriz del laberinto.
            start_y (int): Posición Y inicial en la matriz del laberinto.
            matriz (list | None): La matriz del laberinto. Si es None, no se validan paredes.
            tile_size (int): Tamaño de un 'azulejo' en píxeles.
            x_offset (int): Offset en X para centrar el laberinto.
            y_offset (int): Offset en Y para centrar el laberinto.
        """
        super().__init__()
        self.matriz = matriz
        self.tile_size = tile_size
        self.x = start_x
        self.y = start_y
        self.x_offset = int(x_offset)
        self.y_offset = int(y_offset)

        # Carga de imagen del jugador
        try:
            script_dir = os.path.dirname(__file__)
            image_path = os.path.join(script_dir, '..', 'assets', 'jugador.png.png')
            img = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(img, (tile_size, tile_size))
        except pygame.error:
            # Si no encuentra la imagen, se crea un cuadrado blanco por defecto
            self.image = pygame.Surface((tile_size, tile_size))
            self.image.fill((255, 255, 255))

        # Posición inicial con offsets
        self.rect = self.image.get_rect()
        self.rect.topleft = (
            self.x * self.tile_size + self.x_offset,
            self.y * self.tile_size + self.y_offset
        )

        # Estado del jugador
        self.vidas = 3
        self.inventario = []
        self.has_idol = False

    def move(self, dx, dy, enemies=None, show_message_callback=None):
        """
        Mueve al jugador una casilla si la nueva posición es válida (no es una pared).
        También revisa colisiones con enemigos si se pasan como argumento.

        Args:
            dx (int): Cambio en la coordenada X (-1, 0, 1).
            dy (int): Cambio en la coordenada Y (-1, 0, 1).
            enemies (list): Lista de enemigos para detectar colisiones.
            show_message_callback (callable): Función para mostrar mensajes al jugador.
        """
        new_x = self.x + dx
        new_y = self.y + dy

        # Si no hay matriz, se mueve libremente
        if self.matriz is None:
            self.x = new_x
            self.y = new_y
        else:
            # Verifica límites y que la celda no sea pared (0 = camino, 1 = muro)
            if 0 <= new_x < len(self.matriz[0]) and 0 <= new_y < len(self.matriz):
                if self.matriz[new_y][new_x] == 0:
                    self.x = new_x
                    self.y = new_y

        # Actualiza rectángulo en pantalla
        self.rect.topleft = (
            self.x * self.tile_size + self.x_offset,
            self.y * self.tile_size + self.y_offset
        )

        # Colisión con enemigos
        if enemies:
            for enemy in enemies:
                if self.rect.colliderect(enemy.rect):
                    self.vidas -= 1
                    if show_message_callback:
                        show_message_callback("⚠️ ¡Un enemigo te ha atrapado!")
                    break
