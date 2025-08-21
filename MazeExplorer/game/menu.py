import pygame
import sys
import os

class MainMenu:
    def __init__(self, surface):
        self.surface = surface
        self.screen_width = self.surface.get_width()
        self.screen_height = self.surface.get_height()

        # Cargar fondo con ruta absoluta relativa al archivo
        base_path = os.path.dirname(os.path.abspath(__file__))
        assets_path = os.path.join(base_path, "..", "assets", "inicio.png")
        self.background = pygame.image.load(assets_path)
        self.background = pygame.transform.scale(
            self.background, (self.screen_width, self.screen_height)
        )

        self.options = ["Nueva Partida", "Cargar Partida", "Instrucciones", "Salir"]
        self.selected_option = 0
        self.font = pygame.font.SysFont("consolas", 36)

    def draw_menu(self):
        # Dibujar fondo
        self.surface.blit(self.background, (0, 0))

        title_font = pygame.font.SysFont("consolas", 50)
        title_text = title_font.render("MAZE EXPLORER", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(self.screen_width // 2, self.screen_height // 4))
        self.surface.blit(title_text, title_rect)

        y_offset = self.screen_height // 2 - 50
        for i, option in enumerate(self.options):
            color = (255, 255, 0) if i == self.selected_option else (200, 200, 200)
            text = self.font.render(option, True, color)
            text_rect = text.get_rect(center=(self.screen_width // 2, y_offset + i * 60))
            self.surface.blit(text, text_rect)

        pygame.display.flip()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Salir"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_option = (self.selected_option - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected_option = (self.selected_option + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN:
                        if self.options[self.selected_option] == "Salir":
                            return "Salir"
                        elif self.options[self.selected_option] == "Instrucciones":
                            self.show_instructions()
                        else:
                            return self.options[self.selected_option]

            self.draw_menu()
            pygame.time.Clock().tick(30)

    def show_instructions(self):
        instruction_font = pygame.font.SysFont("consolas", 18)
        running = True

        title = "¡Bienvenido a Maze Explorer!"
        story_text = ("En una región olvidada por el tiempo, las ruinas de una civilización ancestral "
                      "esconden el Ídolo Dorado de Aram, una reliquia con poderes milenarios. Como "
                      "explorador de la Sociedad de Exploradores Crípticos, has sido elegido para entrar "
                      "al laberinto, recolectar reliquias menores que te darán ventajas y encontrar la "
                      "pieza clave que abrirá la salida. Pero el lugar no está deshabitado. Antiguas "
                      "defensas y criaturas custodian cada pasillo, y sólo tu ingenio, tu memoria y tu "
                      "dominio del terreno te salvarán.")
        objective = "El objetivo es simple: sobrevive, recolecta, resuelve y escapa."
        controls = "Controles: Usa las flechas para moverte y el ingenio para no morir."
        back_message = "Presiona ESC para volver al menú."

        # Función mejorada para dibujar texto con salto de línea y devolver Y final
        def draw_text_wrapped(surface, text, font, color, rect):
            words = text.split(' ')
            lines, current_line = [], ''
            for word in words:
                if font.size(current_line + ' ' + word)[0] < rect.width:
                    current_line += ' ' + word if current_line else word
                else:
                    lines.append(current_line)
                    current_line = word
            lines.append(current_line)

            y_offset = rect.top
            for line in lines:
                text_surface = font.render(line, True, color)
                text_rect = text_surface.get_rect(centerx=self.screen_width // 2, top=y_offset)
                surface.blit(text_surface, text_rect)
                y_offset += font.get_linesize()

            return y_offset

        while running:
            self.surface.blit(self.background, (0, 0))  # Fondo también en instrucciones
            y_offset = 80

            # Título
            title_font = pygame.font.SysFont("consolas", 36)
            title_rendered = title_font.render(title, True, (255, 255, 255))
            title_rect = title_rendered.get_rect(centerx=self.screen_width // 2, top=y_offset)
            self.surface.blit(title_rendered, title_rect)
            y_offset += title_rendered.get_height() + 30

            # Historia
            story_rect = pygame.Rect(self.screen_width // 2 - 320, y_offset, 640, 400)
            story_title_rendered = instruction_font.render("Historia:", True, (255, 255, 255))
            story_title_rect = story_title_rendered.get_rect(centerx=self.screen_width // 2, top=y_offset)
            self.surface.blit(story_title_rendered, story_title_rect)
            y_offset += story_title_rendered.get_height() + 10
            story_rect.top = y_offset
            y_offset = draw_text_wrapped(self.surface, story_text, instruction_font, (255, 255, 255), story_rect)
            y_offset += 30

            # Objetivo
            objective_rendered = instruction_font.render(objective, True, (255, 255, 255))
            objective_rect = objective_rendered.get_rect(centerx=self.screen_width // 2, top=y_offset)
            self.surface.blit(objective_rendered, objective_rect)
            y_offset += objective_rendered.get_height() + 25

            # Controles
            controls_rendered = instruction_font.render(controls, True, (255, 255, 255))
            controls_rect = controls_rendered.get_rect(centerx=self.screen_width // 2, top=y_offset)
            self.surface.blit(controls_rendered, controls_rect)
            y_offset += controls_rendered.get_height() + 30

            # Volver
            back_message_rendered = instruction_font.render(back_message, True, (255, 255, 255))
            back_message_rect = back_message_rendered.get_rect(centerx=self.screen_width // 2, top=y_offset)
            self.surface.blit(back_message_rendered, back_message_rect)

            pygame.display.flip()

            # Eventos
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
