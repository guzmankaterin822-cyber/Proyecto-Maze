import pygame
import sys
import random
import os
import json
import csv

from game.menu import MainMenu
from game.maze_generator import Maze  
from game.player import Player
from game.acechador import Acechador
from game.centinela import Centinela
from game.fantasma import Fantasma
from game.guardian import Guardian
from game.relic import RelojDeArenaRoto, MapaRasgado, AmuletoDePiedra, IdoloDorado, LlaveDeHierro, BrujulaAntigua

# ---------------- RUTAS ----------------
DATA_DIR = os.path.join("data")
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "game", "assets")
LAB_FILE = os.path.join(DATA_DIR, "laberinto.txt")
RELICS_CSV = os.path.join(DATA_DIR, "reliquias.csv")
SAVE_FILE = os.path.join(DATA_DIR, "progreso.json")

# ---------------- NIVELES / TEMÁTICAS ----------------
THEME_ORDER = ["jungle", "desert", "antartida", "playa", "ruins"]  # 5 niveles
BACKGROUND_IMAGES = {
    "jungle": "jungla.png.png",
    "desert": "desierto.png",
    "antartida": "antartida.png",
    "playa": "playa.png",
    "ruins": "ruinas.png",
}
WALL_COLORS = {
    "jungle": (139, 69, 19),
    "desert": (210, 180, 140),
    "antartida": (180, 210, 255),
    "playa": (194, 178, 128),
    "ruins": (105, 105, 105),
}
PATH_COLORS = {
    "jungle": (222, 184, 135),
    "desert": (255, 228, 181),
    "antartida": (230, 245, 255),
    "playa": (255, 245, 214),
    "ruins": (169, 169, 169),
}

# Tamaños de laberinto por nivel (ancho x alto), impares recomendados
MAZE_SIZES = [
    (21, 15),  # Nivel 1
    (23, 17),  # Nivel 2
    (25, 19),  # Nivel 3
    (27, 21),  # Nivel 4
    (29, 23),  # Nivel 5
]

pygame.mixer.init()

musica_nivel1 = os.path.join(ASSETS_DIR, "nivel1.wav")  # o "nivel1.ogg"

# Cargar y reproducir en bucle
pygame.mixer.music.load(musica_nivel1)
pygame.mixer.music.play(-1)  # -1 = se repite infinitamente

# ---------------- PYGAME INIT ----------------
pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.RESIZABLE)  # ventana redimensionable a pantalla actual
pygame.display.set_caption("Maze Explorer")
clock = pygame.time.Clock()
SCREEN_W, SCREEN_H = screen.get_size()
font = pygame.font.SysFont("consolas", 22)
big_font = pygame.font.SysFont("consolas", 40)

# ---------------- UTILIDADES ----------------
def load_bg(theme, surface):
    """Carga y escala la imagen de fondo a las dimensiones actuales de la ventana."""
    fname = BACKGROUND_IMAGES.get(theme)
    if not fname:
        return None
    path = os.path.join(ASSETS_DIR, fname)
    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert()
            w, h = surface.get_size()
            return pygame.transform.scale(img, (w, h))
        except Exception:
            return None
    return None

def safe_enemy_spawn(maze_obj, player_pos):
    """Devuelve una posición válida dentro de los caminos del laberinto."""
    positions = [(x, y) for (x, y) in maze_obj.get_all_paths() if (x, y) != player_pos]
    if not positions:
        return 1, 1
    return random.choice(positions)


def draw_maze(surface, matriz, theme, tile_size, x_offset, y_offset):
    """Dibuja el laberinto respetando offsets para centrarlo."""
    for y in range(len(matriz)):
        for x in range(len(matriz[0])):
            rect = (
                x_offset + x * tile_size,
                y_offset + y * tile_size,
                tile_size,
                tile_size,
            )
            if matriz[y][x] == 1:
                pygame.draw.rect(surface, WALL_COLORS.get(theme, (80, 80, 80)), rect)
            else:
                pygame.draw.rect(surface, PATH_COLORS.get(theme, (180, 180, 180)), rect)

def write_relics_csv(relics_group, tile_size):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(RELICS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["nombre", "tipo", "x", "y"])
        for r in relics_group:
            gx = getattr(r, "x", r.rect.x // tile_size if hasattr(r, "rect") else 0)
            gy = getattr(r, "y", r.rect.y // tile_size if hasattr(r, "rect") else 0)
            writer.writerow([
                getattr(r, "nombre", r.__class__.__name__),
                r.__class__.__name__,
                gx, gy
            ])

def save_game(level_idx, player, matriz, relics_group):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(LAB_FILE, "w", encoding="utf-8") as f:
        for row in matriz:
            f.write("".join(str(c) for c in row) + "\n")
    write_relics_csv(relics_group, tile_size=getattr(player, "tile_size", 32))
    save = {
        "level_idx": level_idx,
        "player": {
            "x": player.x,
            "y": player.y,
            "vidas": getattr(player, "vidas", 3),
            "inventario": [getattr(r, "nombre", r.__class__.__name__) for r in getattr(player, "inventario", [])],
            "has_idol": getattr(player, "has_idol", False),
        },
    }
    with open(SAVE_FILE, "w", encoding="utf-8") as jf:
        json.dump(save, jf, ensure_ascii=False, indent=2)
    return "Progreso guardado"

def load_lab_file():
    with open(LAB_FILE, "r", encoding="utf-8") as f:
        return [[int(c) for c in line.strip()] for line in f.readlines()]

def try_load_game():
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as jf:
            return json.load(jf)
    except Exception:
        return None

def game_over_screen(surface, msg):
    w, h = surface.get_size()
    surface.fill((0, 0, 0))
    t = big_font.render(msg, True, (255, 0, 0))
    surface.blit(t, (w//2 - t.get_width()//2, h//2 - 30))
    s = font.render("Presiona ESC para salir", True, (200, 200, 200))
    surface.blit(s, (w//2 - s.get_width()//2, h//2 + 20))
    pygame.display.flip()
    waiting = True
    while waiting:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                waiting = False

def victory_screen(surface):
    w, h = surface.get_size()
    surface.fill((0, 0, 0))
    t = big_font.render("¡Has completado todos los niveles!", True, (0, 255, 0))
    surface.blit(t, (w//2 - t.get_width()//2, h//2 - 30))
    s = font.render("Presiona ESC para salir", True, (200, 200, 200))
    surface.blit(s, (w//2 - s.get_width()//2, h//2 + 20))
    pygame.display.flip()
    waiting = True
    while waiting:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                waiting = False

 # ajustá el import al path correcto

def build_level(level_index: int, load_from_file: bool = False):
    tile_size = 32
    screen_width, screen_height = screen.get_size()

    # --- Tamaño dinámico según nivel ---
    w, h = MAZE_SIZES[level_index % len(MAZE_SIZES)]

    # --- Generar o cargar laberinto ---
    if load_from_file and os.path.exists(LAB_FILE):
        matriz = load_lab_file()
        maze_width = len(matriz[0]) * tile_size
        maze_height = len(matriz) * tile_size
        # si cargas desde archivo, necesitas reconstruir el grafo
        maze_obj = Maze(len(matriz[0]), len(matriz), tile_size)
        graph = maze_obj.create_graph_from_matrix(matriz)
    else:
        maze_obj = Maze(w, h, tile_size)
        maze_obj.generate_maze(extra_paths=25)
        matriz = maze_obj.get_maze()
        graph = maze_obj.create_graph()
        # guardamos laberinto para futuras cargas
        with open(LAB_FILE, "w", encoding="utf-8") as f:
            for row in matriz:
                f.write("".join(str(c) for c in row) + "\n")

    # offsets para centrar
    maze_width = len(matriz[0]) * tile_size
    maze_height = len(matriz) * tile_size
    x_offset = (screen_width - maze_width) // 2
    y_offset = (screen_height - maze_height) // 2

    theme = THEME_ORDER[level_index % len(THEME_ORDER)]
    background = load_bg(theme, screen)

    # jugador
    start_x, start_y = 1, 1
    player = Player(start_x, start_y, matriz, tile_size, x_offset, y_offset)
    if not hasattr(player, "vidas"):
        player.vidas = 3
    if not hasattr(player, "inventario"):
        player.inventario = []
    player.has_idol = False
    player.tile_size = tile_size

    # posiciones libres
    positions = [(x, y) for (x, y) in maze_obj.get_all_paths() if (x, y) != (player.x, player.y)]
    random.shuffle(positions)

    def safe_pop():
        return positions.pop() if positions else (1, 1)  # fallback seguro

    # reliquias
    relics = pygame.sprite.Group()
    relic_classes = [RelojDeArenaRoto, MapaRasgado, AmuletoDePiedra, LlaveDeHierro, BrujulaAntigua] 
    for cls in relic_classes:
        x, y = safe_pop()
        obj = cls(x, y, tile_size, x_offset, y_offset)
        setattr(obj, "x", x)
        setattr(obj, "y", y)
        relics.add(obj)
    write_relics_csv(relics, tile_size)

    idol_group = pygame.sprite.Group()

   
    
    # enemigos
    enemies = pygame.sprite.Group()

    ex, ey = safe_enemy_spawn(maze_obj, (player.x, player.y))
    enemies.add(Acechador(ex, ey, tile_size, x_offset, y_offset))

    if level_index >= 1:
        cx, cy = safe_enemy_spawn(maze_obj, (player.x, player.y))
        enemies.add(Centinela(cx, cy, tile_size, x_offset, y_offset, graph=graph))
    if level_index >= 2:
        fx, fy = safe_enemy_spawn(maze_obj, (player.x, player.y))
        enemies.add(Fantasma(fx, fy, tile_size, x_offset, y_offset))
    if level_index >= 3:
        gx, gy = safe_enemy_spawn(maze_obj, (player.x, player.y))
        enemies.add(Guardian(gx, gy, tile_size, x_offset, y_offset))
    if level_index >= 4:
        ex2, ey2 = safe_enemy_spawn(maze_obj, (player.x, player.y))
        enemies.add(Acechador(ex2, ey2, tile_size, x_offset, y_offset))


    players = pygame.sprite.Group(player)

    return {
        "theme": theme,
        "background": background,
        "matriz": matriz,
        "graph": graph,          
        "player": player,
        "players": players,
        "relics": relics,
        "idol_group": idol_group,
        "enemies": enemies,
        "non_idol_collected": 0,
        "idol_spawned": False,
        "mensaje": "",
        "mensaje_timer": 0,
        "x_offset": x_offset,
        "y_offset": y_offset,
        "tile_size": tile_size,
    }


def draw_hud(surface, player, level_idx):
    inv = getattr(player, "inventario", [])
    inv_text = ", ".join([getattr(r, "nombre", r.__class__.__name__) for r in inv]) if inv else "Vacío"
    hud1 = font.render(f"Nivel: {level_idx+1}/{len(THEME_ORDER)}  Vidas: {player.vidas}", True, (255, 255, 255))
    hud2 = font.render(f"Inventario: {inv_text}", True, (255, 255, 0))
    surface.blit(hud1, (16, 12))
    surface.blit(hud2, (16, 36))

# ---------------- MENÚ PRINCIPAL ----------------
menu = MainMenu(screen)
op = menu.run()
level_index = 0
state = None

if op == "Nueva Partida":
    state = build_level(level_index, load_from_file=False)
elif op == "Cargar Partida":
    save = try_load_game()
    if save:
        level_index = save.get("level_idx", 0)
        state = build_level(level_index, load_from_file=True)
        p = state["player"]
        pdata = save.get("player", {})
        p.x, p.y = pdata.get("x", p.x), pdata.get("y", p.y)
        # ubicar el rect respetando offsets y tile_size
        p.rect.topleft = (
            state["x_offset"] + p.x * state["tile_size"],
            state["y_offset"] + p.y * state["tile_size"],
        )
        p.vidas = pdata.get("vidas", getattr(p, "vidas", 3))
        p.has_idol = pdata.get("has_idol", False)
    else:
        state = build_level(level_index, load_from_file=False)
else:
    pygame.quit()
    sys.exit()

# ---------------- BUCLE PRINCIPAL ----------------
running = True
while running:
    clock.tick(8)  # velocidad controlada
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            dx, dy = 0, 0
            if event.key in (pygame.K_UP, pygame.K_w): dy = -1
            elif event.key in (pygame.K_DOWN, pygame.K_s): dy = 1
            elif event.key in (pygame.K_LEFT, pygame.K_a): dx = -1
            elif event.key in (pygame.K_RIGHT, pygame.K_d): dx = 1
            elif event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_F5:
                state["mensaje"] = save_game(level_index, state["player"], state["matriz"], state["relics"])
                state["mensaje_timer"] = 40

            if dx != 0 or dy != 0:
                # tu Player.move acepta (dx, dy, enemies=None, show_message_callback=None) – aquí pasamos enemigos
                state["player"].move(dx, dy, state["enemies"])

    # ---------------- RECOGIDA DE RELIQUIAS ----------------
    for relic in pygame.sprite.spritecollide(state["player"], state["relics"], True):
        state["player"].inventario.append(relic)
        state["non_idol_collected"] += 1
        state["mensaje"] = f"Reliquia obtenida: {getattr(relic, 'nombre', relic.__class__.__name__)}"
        state["mensaje_timer"] = 40

    # Aparece el Ídolo tras 2 reliquias normales
    if (not state["idol_spawned"]) and state["non_idol_collected"] >= 2 and len(state["idol_group"]) == 0:
        libres = [(x, y) for y in range(len(state["matriz"])) for x in range(len(state["matriz"][0]))
                  if state["matriz"][y][x] == 0 and (x, y) != (state["player"].x, state["player"].y)]
        if libres:
            sx, sy = random.choice(libres)
            idol = IdoloDorado(sx, sy, state["tile_size"], state["x_offset"], state["y_offset"])
            setattr(idol, "x", sx)
            setattr(idol, "y", sy)
            state["idol_group"].add(idol)
            state["idol_spawned"] = True
            state["mensaje"] = " ¡El Ídolo Dorado ha aparecido!"
            state["mensaje_timer"] = 60

    # Recoger Ídolo
    idol_hit = pygame.sprite.spritecollide(state["player"], state["idol_group"], True)
    if idol_hit:
        state["player"].has_idol = True
        state["mensaje"] = "¡Recogiste el Ídolo Dorado!"
        state["mensaje_timer"] = 60

    # ---------------- CAMBIO AUTOMÁTICO DE NIVEL ----------------
    if state["player"].has_idol:
        state["mensaje"] = "¡Ídolo recogido! Avanzando de nivel..."
        state["mensaje_timer"] = 60
        level_index += 1
        if level_index >= len(THEME_ORDER):
            victory_screen(screen)
            break
        state = build_level(level_index, load_from_file=False)

    # ---------------- LÓGICA ENEMIGOS ----------------
    for enemy in list(state["enemies"]):
        try:
            if isinstance(enemy, Acechador):
                enemy.update_movement(state["player"], state.get("graph"))
            elif isinstance(enemy, (Guardian, Fantasma)):
                enemy.update_movement(state.get("graph"), (state["player"].x, state["player"].y))
            else:
                enemy.update_movement()
        except TypeError:
            try:
                enemy.update_movement()
            except Exception:
                pass


    # ---------------- CHEQUEO DE VIDAS / GAME OVER ----------------
    if getattr(state["player"], "vidas", 0) <= 0:
        game_over_screen(screen, "Game Over")
        break

    # ---------------- DIBUJO ----------------
    if state["background"]:
        # re-escala por si la ventana cambió de tamaño
        if state["background"].get_size() != screen.get_size():
            state["background"] = load_bg(state["theme"], screen)
        screen.blit(state["background"], (0, 0))
    else:
        screen.fill((50, 50, 50))

    draw_maze(screen, state["matriz"], state["theme"], state["tile_size"], state["x_offset"], state["y_offset"])
    state["relics"].draw(screen)
    state["idol_group"].draw(screen)
    state["enemies"].draw(screen)
    state["players"].draw(screen)
    draw_hud(screen, state["player"], level_index)

    # Mensajes
    if state["mensaje_timer"] > 0 and state["mensaje"]:
        text_surface = font.render(state["mensaje"], True, (255, 255, 0))
        screen.blit(text_surface, (50, 50))
        state["mensaje_timer"] -= 1

    pygame.display.flip()

pygame.quit()
sys.exit()
