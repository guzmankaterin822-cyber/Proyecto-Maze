# game/fog.py

# class FogOfWar:
#     def __init__(self, maze, vision_radius=2):
#         self.maze = maze
#         self.vision_radius = vision_radius
#         self.revealed = [[False for _ in row] for row in maze]

#     def reveal(self, x, y):
#         for dy in range(-self.vision_radius, self.vision_radius + 1):
#             for dx in range(-self.vision_radius, self.vision_radius + 1):
#                 nx, ny = x + dx, y + dy
#                 if 0 <= ny < len(self.maze) and 0 <= nx < len(self.maze[0]):
#                     self.revealed[ny][nx] = True

#     def is_visible(self, x, y):
#         return self.revealed[y][x]
