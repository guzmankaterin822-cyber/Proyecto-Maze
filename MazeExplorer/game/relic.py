import pygame
import os

# ---------------- RUTAS ----------------
# La clase Relic ahora acepta el offset para centrar la reliquia en el laberinto.
class Relic(pygame.sprite.Sprite):
    def __init__(self, x, y, tile_size=30, x_offset=0, y_offset=0, image_path=None, color=(255, 215, 0)):
        super().__init__()
        self.tile_size = tile_size
        self.image = pygame.Surface((self.tile_size, self.tile_size))
        
        if image_path:
            try:
                script_dir = os.path.dirname(__file__)
                full_path = os.path.join(script_dir, '..', 'assets', image_path)
                original_image = pygame.image.load(full_path).convert_alpha()
                self.image = pygame.transform.scale(original_image, (self.tile_size, self.tile_size))
            except pygame.error:
                print(f"Error: No se pudo cargar la imagen de la reliquia '{image_path}'. Usando color sólido.")
                self.image.fill(color)
        else:
            self.image.fill(color)
            
        self.rect = self.image.get_rect()
        # Se añaden los offsets al cálculo de la posición para centrar el sprite
        self.rect.topleft = (x * self.tile_size + x_offset, y * self.tile_size + y_offset)
        self.nombre = "Reliquia Base"
        self.descripcion = ""

    def usar(self, jugador, laberinto):
        print(f"No se puede usar {self.nombre}.")

# ------------------ RELIQUIAS ------------------

class RelojDeArenaRoto(Relic):
    # El constructor ahora acepta los offsets y se los pasa a la clase base
    def __init__(self, x, y, tile_size, x_offset, y_offset):
        super().__init__(x, y, tile_size, x_offset, y_offset, image_path='reloj.png', color=(160, 82, 45))
        self.nombre = "Reloj de Arena Roto"
        self.descripcion = "Permite rebobinar el tiempo 3 pasos atrás."

    def usar(self, jugador, laberinto):
        print("Usando Reloj de Arena Roto...")
        for _ in range(3):
            jugador.undo_move()
        jugador.inventario.remove(self)

class MapaRasgado(Relic):
    # El constructor ahora acepta los offsets y se los pasa a la clase base
    def __init__(self, x, y, tile_size, x_offset, y_offset):
        super().__init__(x, y, tile_size, x_offset, y_offset, image_path='mapa.png', color=(139, 69, 19))
        self.nombre = "Mapa rasgado"
        self.descripcion = "Otorga una vida extra al jugador."

    def usar(self, jugador, laberinto):
        print("🗺️ Usando Mapa Rasgado...")
        jugador.vidas += 1
        print(f"¡Has ganado una vida extra! Ahora tienes {jugador.vidas} vidas.")
        jugador.inventario.remove(self)

class AmuletoDePiedra(Relic):
    # El constructor ahora acepta los offsets y se los pasa a la clase base
    def __init__(self, x, y, tile_size, x_offset, y_offset):
        super().__init__(x, y, tile_size, x_offset, y_offset, image_path='amuleto.png.png', color=(0, 191, 255))
        self.nombre = "Amuleto de piedra"
        self.descripcion = "Te salva de una colisión con un enemigo."
        
    def usar(self, jugador, laberinto):
        pass  # efecto pasivo

class IdoloDorado(Relic):
    # El constructor ahora acepta los offsets y se los pasa a la clase base
    def __init__(self, x, y, tile_size, x_offset, y_offset):
        super().__init__(x, y, tile_size, x_offset, y_offset, image_path='idolo.png', color=(255, 215, 0))
        self.nombre = "Ídolo Dorado"
        self.descripcion = "Clave para ganar el juego."

    def usar(self, jugador, laberinto):
        pass  # efecto pasivo

class BrujulaAntigua(Relic):
    # El constructor ahora acepta los offsets y se los pasa a la clase base
    def __init__(self, x, y, tile_size, x_offset, y_offset):
        super().__init__(x, y, tile_size, x_offset, y_offset, image_path='brujula.png', color=(255, 140, 0))
        self.nombre = "Brújula Antigua"
        self.descripcion = "Muestra la dirección hacia el Ídolo Dorado."

    def usar(self, jugador, laberinto):
        print("Usando la Brújula Antigua...")
        idol = None
        for r in jugador.inventario:
            if isinstance(r, IdoloDorado):
                idol = r
                break
        if not idol:
            print("La brújula vibra, pero no detecta el Ídolo aún...")
            return
        dx = idol.rect.x // self.tile_size - jugador.x
        dy = idol.rect.y // self.tile_size - jugador.y
        if abs(dx) > abs(dy):
            direccion = "Este" if dx > 0 else "Oeste"
        else:
            direccion = "Sur" if dy > 0 else "Norte"
        print(f"La brújula apunta hacia el {direccion}.")
        jugador.inventario.remove(self)

class LlaveDeHierro(Relic):
    # El constructor ahora acepta los offsets y se los pasa a la clase base
    def __init__(self, x, y, tile_size, x_offset, y_offset):
        super().__init__(x, y, tile_size, x_offset, y_offset, image_path='llave.png', color=(192, 192, 192))
        self.nombre = "Llave de Hierro"
        self.descripcion = "Permite abrir un muro adyacente."

    def usar(self, jugador, laberinto):
        print("Usando la Llave de Hierro...")
        for dx, dy in [(0,1),(0,-1),(1,0),(-1,0)]:
            nx, ny = jugador.x + dx, jugador.y + dy
            if 0 <= nx < len(laberinto[0]) and 0 <= ny < len(laberinto):
                if laberinto[ny][nx] == 1:
                    laberinto[ny][nx] = 0
                    print(f"Un muro en ({nx},{ny}) fue destruido.")
                    break
        jugador.inventario.remove(self)
