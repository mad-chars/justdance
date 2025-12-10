import pygame
import sys
import random
from PIL import Image

pygame.init()
pygame.mixer.init()

# --- Configuración ---
ANCHO, ALTO = 800, 600
FPS = 60
VENTANA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Just Dance - Makey Makey")

# --- Configuración de Colores ---
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
GRIS = (40, 40, 40)
AZUL_OSCURO = (20, 30, 60)
AZUL_CLARO = (100, 150, 255)
ROSA = (255, 100, 200)
AMARILLO = (255, 220, 80)
VERDE = (100, 255, 150)

FUENTE = pygame.font.SysFont("arial", 28)
FUENTE_TITULO = pygame.font.SysFont("arial", 52, bold=True)
FUENTE_SUBTITULO = pygame.font.SysFont("arial", 36, bold=True)
FUENTE_PEQUEÑA = pygame.font.SysFont("arial", 20)
clock = pygame.time.Clock()

# --- Cargar imágenes PNG / GIF ---
def cargar_imagen(ruta):
    img = pygame.image.load(ruta).convert_alpha()
    return img

# Función para cargar GIF animado como frames
def cargar_gif_animado(ruta, ancho, alto):
    try:
        gif = Image.open(ruta)
        frames = []
        durations = []
        
        for frame_idx in range(gif.n_frames):
            gif.seek(frame_idx)
            # Convertir PIL Image a Pygame Surface
            frame_rgb = gif.convert("RGBA")
            frame_surface = pygame.image.fromstring(
                frame_rgb.tobytes(), frame_rgb.size, "RGBA"
            )
            # Escalar al tamaño deseado
            frame_surface = pygame.transform.smoothscale(frame_surface, (ancho, alto))
            frames.append(frame_surface)
            
            # Obtener duración del frame
            duration = gif.info.get('duration', 100) / 1000.0  # Convertir a segundos
            durations.append(duration)
        
        return frames, durations
    except:
        return [], []

# Flechas
arrow_images = {
    "left": {
        "idle": cargar_imagen("izq2.png"),
        "press": cargar_imagen("izq1.png"),
    },
    "right": {
        "idle": cargar_imagen("der1.png"),
        "press": cargar_imagen("der2.png"),
    },
    "up": {
        "idle": cargar_imagen("arr2.png"),
        "press": cargar_imagen("arr1.png"),
    },
    "down": {
        "idle": cargar_imagen("aba1.png"),
        "press": cargar_imagen("aba2.png"),
    },
}

# --- Canciones ---
SONGS = [
    {
        "name": "Party_Rock",
        "file": "Party_Rock.mp3",
        "dance": "Dance1.gif",
        "steps": []
    },
    {
        "name": "One_Direction",
        "file": "One_Direction.mp3",
        "dance": "Dance2.gif",
        "steps": []
    },
]

# Coreografía base de ejemplo (puedes ajustar)
SONGS[0]["steps"] = [
    (1.0, "left"), (1.8, "down"), (2.6, "right"), (3.4, "up"),
    (4.2, "left"), (5.0, "down"), (5.8, "right"), (6.6, "up"),
]

SONGS[1]["steps"] = [
    (1.0, "up"), (1.8, "right"), (2.6, "down"), (3.4, "left"),
    (4.2, "up"), (5.0, "right"), (5.8, "down"), (6.6, "left"),
]

# --- Posiciones ---
LANES = {
    "left": ANCHO // 2 - 96,
    "down": ANCHO // 2 - 32,
    "up":   ANCHO // 2 + 32,
    "right": ANCHO // 2 + 96,
}
HIT_LINE_Y = ALTO - 120
SPEED = 250
SPAWN_ADELANTO = 1.8
RANDOM_INTERVAL = 0.9

pressed_state = {
    "left": {"active": False, "timer": 0.0},
    "right": {"active": False, "timer": 0.0},
    "up": {"active": False, "timer": 0.0},
    "down": {"active": False, "timer": 0.0},
}

# --- Clase Flecha ---
class Flecha:
    def __init__(self, direction, impact_time):
        self.direction = direction
        self.x = LANES[direction]
        self.y = HIT_LINE_Y - SPEED * SPAWN_ADELANTO
        self.impact_time = impact_time
        self.hit = False
        self.missed = False

    def update(self, dt):
        self.y += SPEED * dt
        if self.y > ALTO:
            self.missed = True

    def draw(self, surface):
        img = arrow_images[self.direction]["idle"]
        rect = img.get_rect(center=(self.x, self.y))
        surface.blit(img, rect)

# ============================================
# SECCIÓN: MENÚ PRINCIPAL MEJORADO
# ============================================
# Este módulo contiene funciones para crear
# un menú principal atractivo y bien organizado

def dibujar_texto(v, txt, x, y, color=BLANCO, centro=True):
    """Función básica para dibujar texto en la pantalla."""
    surf = FUENTE.render(txt, True, color)
    rect = surf.get_rect()
    if centro:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    v.blit(surf, rect)

def dibujar_fondo_textura(superficie, color_base, color_secundario):
    """Dibuja un fondo limpio con color sólido. """
    superficie.fill(color_base)

def dibujar_titulo_menu(superficie, titulo, x, y, color=BLANCO):
    """Dibuja un título grande con estilo para el menú."""
    surf = FUENTE_TITULO.render(titulo, True, color)
    rect = surf.get_rect(center=(x, y))
    # Dibuja sombra
    surf_sombra = FUENTE_TITULO.render(titulo, True, NEGRO)
    rect_sombra = surf_sombra.get_rect(center=(x + 3, y + 3))
    superficie.blit(surf_sombra, rect_sombra)
    # Dibuja el texto principal
    superficie.blit(surf, rect)

def dibujar_boton_menu(superficie, texto, x, y, ancho, alto, color_fondo, color_texto, numero_tecla):
    """ Dibuja un botón interactivo para seleccionar canciones. """
    # Dibujar cuadro del botón
    rect = pygame.Rect(x - ancho // 2, y - alto // 2, ancho, alto)
    pygame.draw.rect(superficie, color_fondo, rect, border_radius=15)
    pygame.draw.rect(superficie, color_texto, rect, 3, border_radius=15)
    
    # Dibujar texto del botón
    surf_texto = FUENTE_SUBTITULO.render(texto, True, color_texto)
    rect_texto = surf_texto.get_rect(center=(x, y - 15))
    superficie.blit(surf_texto, rect_texto)
    
    # Dibujar número de tecla
    surf_tecla = FUENTE_PEQUEÑA.render(f"Presiona {numero_tecla}", True, color_texto)
    rect_tecla = surf_tecla.get_rect(center=(x, y + 20))
    superficie.blit(surf_tecla, rect_tecla)

def dibujar_instrucciones(superficie, texto, x, y, color=BLANCO):
    """Dibuja instrucciones en la parte inferior del menú."""
    surf = FUENTE_PEQUEÑA.render(texto, True, color)
    rect = surf.get_rect(center=(x, y))
    superficie.blit(surf, rect)

def menu_principal():
    """Función principal del menú. Muestra opciones de canciones disponibles y maneja la selección."""
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    juego(SONGS[0])
                if event.key == pygame.K_2:
                    juego(SONGS[1])

        # Dibujar fondo con textura
        dibujar_fondo_textura(VENTANA, AZUL_OSCURO, AZUL_CLARO)
        
        # Espacio para logo
        pygame.draw.rect(VENTANA, AZUL_CLARO, (ANCHO // 2 - 100, 20, 200, 80), 2, border_radius=10)
        # Intenta cargar logo si existe
        try:
            logo = cargar_imagen("logo.png")
            # Calcular escala manteniendo relación de aspecto
            ancho_max = 180
            alto_max = 60
            escala = min(ancho_max / logo.get_width(), alto_max / logo.get_height())
            nuevo_ancho = int(logo.get_width() * escala)
            nuevo_alto = int(logo.get_height() * escala)
            logo_escalado = pygame.transform.smoothscale(logo, (nuevo_ancho, nuevo_alto))
            rect_logo = logo_escalado.get_rect(center=(ANCHO // 2, 60))
            VENTANA.blit(logo_escalado, rect_logo)
        except:
            # Si no existe logo, muestra un texto placeholder
            surf_logo = FUENTE_PEQUEÑA.render("LOGO", True, AZUL_CLARO)
            rect_logo = surf_logo.get_rect(center=(ANCHO // 2, 60))
            VENTANA.blit(surf_logo, rect_logo)
        
        # Nombre de la institución
        surf_instituto = FUENTE_PEQUEÑA.render("Instituto Simón Bolívar", True, VERDE)
        rect_instituto = surf_instituto.get_rect(center=(ANCHO // 2, 115))
        VENTANA.blit(surf_instituto, rect_instituto)
        
        # Título principal
        dibujar_titulo_menu(VENTANA, "JUST DANCE", ANCHO // 2, 180, ROSA)
        
        # Subtítulo
        surf_subtitulo = FUENTE_SUBTITULO.render("Makey Makey Edition", True, AMARILLO)
        rect_subtitulo = surf_subtitulo.get_rect(center=(ANCHO // 2, 250))
        VENTANA.blit(surf_subtitulo, rect_subtitulo)
        
        # Línea decorativa
        pygame.draw.line(VENTANA, VERDE, (100, 290), (ANCHO - 100, 290), 3)
        
        # Sección de selección de canciones
        dibujar_texto(VENTANA, "Selecciona una canción:", ANCHO // 2, 330, BLANCO)
        
        # Botones de canciones
        dibujar_boton_menu(VENTANA, "Party Rock", ANCHO // 2 - 200, 420, 280, 80, ROSA, BLANCO, "1")
        dibujar_boton_menu(VENTANA, "WMYB", ANCHO // 2 + 200, 420, 280, 80, AZUL_CLARO, BLANCO, "2")
        
        # Línea decorativa inferior
        pygame.draw.line(VENTANA, VERDE, (100, 500), (ANCHO - 100, 500), 3)
        
        # Instrucciones
        dibujar_instrucciones(VENTANA, "Usa las FLECHAS del teclado o Makey Makey para jugar", ANCHO // 2, 540, AMARILLO)
        dibujar_instrucciones(VENTANA, "Presiona ESC en el juego para regresar al menú", ANCHO // 2, 570, BLANCO)

        pygame.display.flip()
        clock.tick(FPS)

# --- Menú principal (función antigua) ---
# Esta sección se mantiene para compatibilidad pero ya no se usa
# Las nuevas funciones están arriba en la sección "MENÚ PRINCIPAL MEJORADO"

# --- Juego principal ---
def juego(song):
    # Reset estados de flechas
    for d in pressed_state:
        pressed_state[d]["active"] = False
        pressed_state[d]["timer"] = 0.0

    # Cargar GIF animado para el fondo
    dance_frames, dance_durations = cargar_gif_animado(song["dance"], ANCHO, ALTO)
    current_frame = 0
    frame_timer = 0.0

    # Cargar música
    pygame.mixer.music.load(song["file"])
    pasos = song["steps"]
    pasos_lanzados = [False] * len(pasos)
    flechas = []

    puntaje = 0
    combo = 0
    last_random_spawn = 0.0

    pygame.mixer.music.play()
    start_ticks = pygame.time.get_ticks()
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        # Actualizar animación del GIF
        if dance_frames:
            frame_timer += dt
            if frame_timer >= dance_durations[current_frame]:
                frame_timer = 0.0
                current_frame = (current_frame + 1) % len(dance_frames)

        # Eventos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop(); pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.mixer.music.stop(); running = False

                direction = None
                if event.key == pygame.K_LEFT: direction = "left"
                elif event.key == pygame.K_RIGHT: direction = "right"
                elif event.key == pygame.K_UP: direction = "up"
                elif event.key == pygame.K_DOWN: direction = "down"

                if direction:
                    pressed_state[direction]["active"] = True
                    pressed_state[direction]["timer"] = 0.5

                    best_arrow = None
                    best_dist = 9999
                    for flecha in flechas:
                        if flecha.direction == direction and not flecha.hit:
                            dist = abs(flecha.y - HIT_LINE_Y)
                            if dist < best_dist:
                                best_arrow = flecha
                                best_dist = dist

                    if best_arrow and best_dist < 40:
                        best_arrow.hit = True
                        combo += 1
                        puntaje += 100 * combo
                    else:
                        combo = 0

        # Actualizar estado visual de flechas fijas
        for d in pressed_state:
            if pressed_state[d]["active"]:
                pressed_state[d]["timer"] -= dt
                if pressed_state[d]["timer"] <= 0:
                    pressed_state[d]["active"] = False

        current_time = (pygame.time.get_ticks() - start_ticks) / 1000.0

        # Lanzar coreografía predefinida
        for i, (t, d) in enumerate(pasos):
            if not pasos_lanzados[i] and current_time >= t - SPAWN_ADELANTO:
                flechas.append(Flecha(d, t))
                pasos_lanzados[i] = True

        # Lanzar flechas aleatorias durante toda la canción
        if current_time - last_random_spawn >= RANDOM_INTERVAL:
            d = random.choice(["up", "down", "left", "right"])
            flechas.append(Flecha(d, current_time + SPAWN_ADELANTO))
            last_random_spawn = current_time

        # Actualizar flechas
        for f in flechas:
            if not f.hit:
                f.update(dt)

        flechas = [f for f in flechas if not (f.hit or f.missed)]

        # --- DIBUJAR ---
        # Dibujar fondo animado (GIF)
        if dance_frames:
            VENTANA.blit(dance_frames[current_frame], (0, 0))
        else:
            VENTANA.fill(NEGRO)

        # Línea de impacto
        pygame.draw.line(
            VENTANA, BLANCO,
            (ANCHO//2 - 140, HIT_LINE_Y),
            (ANCHO//2 + 140, HIT_LINE_Y),
            3
        )

        # Flechas fijas (zona de impacto)
        for d, x in LANES.items():
            img = arrow_images[d]["press" if pressed_state[d]["active"] else "idle"]
            rect = img.get_rect(center=(x, HIT_LINE_Y))
            VENTANA.blit(img, rect)

        # Flechas que caen
        for f in flechas:
            f.draw(VENTANA)

        # HUD
        dibujar_texto(VENTANA, song["name"], 20, 20, BLANCO, centro=False)
        dibujar_texto(VENTANA, f"Puntaje: {puntaje}", 20, 60, BLANCO, centro=False)
        dibujar_texto(VENTANA, f"Combo: {combo}", 20, 100, BLANCO, centro=False)
        dibujar_texto(VENTANA, "ESC para regresar al menú", 20, 140, BLANCO, centro=False)

        # Fin de canción
        if not pygame.mixer.music.get_busy() and current_time > 2:
            running = False

        pygame.display.flip()

    pygame.mixer.music.stop()


if __name__ == "__main__":
    menu_principal()