import pygame
import os
import random

class Maze:
    def __init__(self, width, height, tile_size=30, x_offset=0, y_offset=0):
        self.width = width if width % 2 != 0 else width + 1
        self.height = height if height % 2 != 0 else height + 1
        self.tile_size = tile_size
        self.x_offset = x_offset
        self.y_offset = y_offset
        self.maze = [[1 for _ in range(self.width)] for _ in range(self.height)]
        self.path_cells = self.get_all_paths() # Almacena todas las celdas de camino

    def generate_maze(self, extra_paths=20):
        def is_valid(x, y):
            return 0 < x < self.width - 1 and 0 < y < self.height - 1

        def dfs(x, y):
            self.maze[y][x] = 0
            directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
            random.shuffle(directions)

            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if is_valid(nx, ny) and self.maze[ny][nx] == 1:
                    self.maze[y + dy // 2][x + dx // 2] = 0
                    dfs(nx, ny)

        dfs(1, 1)

        self.maze[1][1] = 0

        for _ in range(extra_paths):
            x = random.randrange(1, self.width - 1)
            y = random.randrange(1, self.height - 1)
            if self.maze[y][x] == 1:
                self.maze[y][x] = 0
        
        # Después de generar, actualiza la lista de celdas de camino
        self.path_cells = self.get_all_paths()

    def get_all_paths(self):
        """Devuelve una lista de todas las celdas de camino válidas."""
        return [(x, y) for y in range(self.height) 
                        for x in range(self.width) 
                        if self.maze[y][x] == 0]

    def create_graph(self):
        graph = {}
        for y in range(self.height):
            for x in range(self.width):
                if self.maze[y][x] == 0:
                    node = (x, y)
                    neighbors = []
                    for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.width and 0 <= ny < self.height:
                            if self.maze[ny][nx] == 0:
                                neighbors.append((nx, ny))
                    graph[node] = neighbors
        return graph

    def save_to_file(self, filename):
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w') as f:
            for row in self.maze:
                f.write("".join(str(cell) for cell in row) + "\n")

    def get_maze(self):
        return self.maze
    
    def draw(self, screen):
        wall_color = (70, 70, 70)
        path_color = (35, 35, 35) # Color del camino
        
        for y in range(self.height):
            for x in range(self.width):
                if self.maze[y][x] == 1: # Es una pared
                    rect = pygame.Rect(self.x_offset + x * self.tile_size, self.y_offset + y * self.tile_size, self.tile_size, self.tile_size)
                    pygame.draw.rect(screen, wall_color, rect)
                else: # Es un camino, dibuja un cuadrado oscuro
                    rect = pygame.Rect(self.x_offset + x * self.tile_size, self.y_offset + y * self.tile_size, self.tile_size, self.tile_size)
                    pygame.draw.rect(screen, path_color, rect)
