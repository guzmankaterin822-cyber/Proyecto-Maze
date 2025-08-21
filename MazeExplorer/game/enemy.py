# import pygame
# import random
# import os

# class Enemy(pygame.sprite.Sprite):
#     # def __init__(self, x, y, tile_size=30):
#         super().__init__()
        
#         # Obtiene la ruta del archivo del script y busca la imagen en la carpeta 'assets'
#         script_dir = os.path.dirname(__file__)
#         image_path = os.path.join(script_dir, '..', 'assets', 'enemy.png.png')
        
#         print(f"Buscando imagen del enemigo en: {image_path}")

#         try:
            
#             original_image = pygame.image.load(image_path).convert_alpha()
#             self.image = pygame.transform.scale(original_image, (tile_size, tile_size))
#         except pygame.error as e:
            
#             print(f"ERROR: No se pudo cargar la imagen del enemigo: {e}")
#             print("Usando color sólido.")
#             self.image = pygame.Surface((tile_size, tile_size))
#             self.image.fill((255, 0, 0))  # Rojo
        
#         self.rect = self.image.get_rect()
#         self.rect.topleft = (x * tile_size, y * tile_size)
#         self.x, self.y = x, y
#         self.tile_size = tile_size

#     def move(self, maze_matrix):
#         # Mueve al enemigo aleatoriamente a una celda vecina válida
#         directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
#         random.shuffle(directions)

#         for dx, dy in directions:
#             new_x, new_y = self.x + dx, self.y + dy

#             if 0 <= new_x < len(maze_matrix[0]) and 0 <= new_y < len(maze_matrix):
#                 if maze_matrix[new_y][new_x] == 0:  # Si es un camino
#                     self.x, self.y = new_x, new_y
#                     self.rect.topleft = (self.x * self.tile_size, self.y * self.tile_size)
#                     break