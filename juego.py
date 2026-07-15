import pygame
import sys
import random
import math

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pulso Neón")
clock = pygame.time.Clock()

# ── COLORES ──
BLACK       = (0,   0,   0)
NEON_BLUE   = (0,   255, 255)
NEON_PINK   = (255, 20,  147)
NEON_GREEN  = (57,  255, 20)
NEON_YELLOW = (255, 255, 0)
NEON_PURPLE = (180, 0,   255)
NEON_ORANGE = (255, 140, 0)
WHITE       = (255, 255, 255)
DARK_GRID   = (0,   25,  40)

# ── FUENTES ──
font_big    = pygame.font.SysFont("Courier New", 72, bold=True)
font_med    = pygame.font.SysFont("Courier New", 36, bold=True)
font_small  = pygame.font.SysFont("Courier New", 26, bold=True)
font_ui     = pygame.font.SysFont("Courier New", 24, bold=True)

# ── PARÁMETROS DEL JUEGO ──
PADDLE_W, PADDLE_H = 120, 14
BALL_R = 10
BRICK_ROWS = 6
BRICK_COLS = 10
BRICK_W = WIDTH // BRICK_COLS
BRICK_H = 28
BRICK_COLORS = [NEON_BLUE, NEON_PINK, NEON_GREEN, NEON_YELLOW, NEON_PURPLE, NEON_ORANGE]

# ── ESTADOS ──
STATE_MENU  = "menu"
STATE_PLAY  = "play"
STATE_WIN   = "win"
STATE_LOSE  = "lose"
state = STATE_MENU

# ─────────────────────────────────────────
# FONDO ANIMADO (cuadrícula + pulsos)
# ─────────────────────────────────────────
bg_time = 0.0
# Estrellas/partículas del fondo
particles = []
for _ in range(60):
    particles.append({
        "x": random.randint(0, WIDTH),
        "y": random.randint(0, HEIGHT),
        "r": random.uniform(1, 3),
        "speed": random.uniform(0.2, 0.8),
        "color_idx": random.randint(0, len(NEON_COLORS := [NEON_BLUE, NEON_PINK, NEON_GREEN, NEON_PURPLE])-1),
        "alpha": random.randint(60, 200),
    })

def draw_background(t):
    screen.fill((0, 5, 15))

    # Cuadrícula de perspectiva (retro synthwave)
    grid_col = (0, 35, 55)
    # Líneas horizontales
    horizon_y = HEIGHT // 2
    num_h = 18
    for i in range(num_h):
        prog = (i / num_h)
        y = int(horizon_y + (HEIGHT - horizon_y) * (prog ** 1.4))
        pulse = int(math.sin(t * 2 - prog * 4) * 8)
        bright = int(20 + prog * 45 + pulse)
        bright = max(0, min(80, bright))
        col = (0, bright, bright + 20)
        pygame.draw.line(screen, col, (0, y), (WIDTH, y), 1)

    # Líneas verticales en perspectiva
    num_v = 14
    vp_x = WIDTH // 2
    for i in range(num_v + 1):
        t_v = i / num_v
        x_bottom = int(t_v * WIDTH)
        x_top    = int(vp_x + (t_v - 0.5) * WIDTH * 0.18)
        pulse_v  = int(math.sin(t * 1.5 + i * 0.4) * 5)
        bright   = int(15 + abs(t_v - 0.5) * 60 + pulse_v)
        col      = (0, max(0, bright - 5), max(0, bright + 10))
        pygame.draw.line(screen, col, (x_bottom, HEIGHT), (x_top + pulse_v, horizon_y), 1)

    # Partículas flotantes
    for p in particles:
        p["y"] -= p["speed"]
        if p["y"] < -5:
            p["y"] = HEIGHT + 5
            p["x"] = random.randint(0, WIDTH)
        base_col = NEON_COLORS[p["color_idx"]]
        a = int(p["alpha"] * (0.5 + 0.5 * math.sin(t * 2 + p["x"])))
        a = max(30, min(220, a))
        s_surf = pygame.Surface((int(p["r"]*2+1), int(p["r"]*2+1)), pygame.SRCALPHA)
        pygame.draw.circle(s_surf, (*base_col, a), (int(p["r"]), int(p["r"])), int(p["r"]))
        screen.blit(s_surf, (int(p["x"] - p["r"]), int(p["y"] - p["r"])))

    # Línea del horizonte brillante
    glow_col_a = int(160 + math.sin(t * 3) * 80)
    glow_col_a = max(60, min(240, glow_col_a))
    for gw in range(4, 0, -1):
        gs = pygame.Surface((WIDTH, gw * 2), pygame.SRCALPHA)
        gc = (0, glow_col_a, 255, int(40 / gw))
        gs.fill(gc)
        screen.blit(gs, (0, HEIGHT // 2 - gw))
    pygame.draw.line(screen, (0, glow_col_a, 255), (0, HEIGHT//2), (WIDTH, HEIGHT//2), 2)

# ─────────────────────────────────────────
# TEXTO NEON CON BRILLO
# ─────────────────────────────────────────
def draw_neon_text(surface, font, text, color, cx, cy, glow_radius=3):
    """Texto con halo/glow neón."""
    for g in range(glow_radius, 0, -1):
        glow_surf = font.render(text, True, tuple(min(255, c) for c in color))
        ga = pygame.Surface(glow_surf.get_size(), pygame.SRCALPHA)
        ga.fill((0,0,0,0))
        ga.blit(glow_surf, (0,0))
        # Escalamos ligeramente para el halo
        scaled = pygame.transform.scale(ga,
            (glow_surf.get_width() + g*4, glow_surf.get_height() + g*2))
        scaled.set_alpha(int(80 / g))
        surface.blit(scaled, (cx - scaled.get_width()//2, cy - scaled.get_height()//2))
    # Texto principal
    txt_surf = font.render(text, True, color)
    surface.blit(txt_surf, (cx - txt_surf.get_width()//2, cy - txt_surf.get_height()//2))

# ─────────────────────────────────────────
# BOTÓN NEÓN
# ─────────────────────────────────────────
def draw_neon_button(surface, rect, text, color, font, t, hover=False):
    pulse = int(math.sin(t * 4) * 15)
    c = tuple(min(255, v + (30 if hover else 0)) for v in color)
    # Sombra/glow
    for g in range(5, 0, -1):
        gs = pygame.Surface((rect.width + g*4, rect.height + g*4), pygame.SRCALPHA)
        pygame.draw.rect(gs, (*c, int(30 / g)), (0,0,rect.width+g*4, rect.height+g*4), border_radius=10)
        surface.blit(gs, (rect.x - g*2, rect.y - g*2))
    # Fondo oscuro
    pygame.draw.rect(surface, (10, 10, 20), rect, border_radius=8)
    # Borde neón pulsante
    bw = 2 + (1 if hover else 0)
    pygame.draw.rect(surface, c, rect, bw, border_radius=8)
    # Brillo superior
    brillo = pygame.Surface((rect.width - 8, rect.height // 2), pygame.SRCALPHA)
    brillo.fill((255,255,255, 18 + pulse))
    surface.blit(brillo, (rect.x+4, rect.y+4))
    # Texto
    draw_neon_text(surface, font, text, c, rect.centerx, rect.centery, glow_radius=2)

def button_hovered(rect):
    mx, my = pygame.mouse.get_pos()
    return rect.collidepoint(mx, my)

# ─────────────────────────────────────────
# INICIALIZAR JUEGO
# ─────────────────────────────────────────
def init_game():
    global paddle, ball, ball_vx, ball_vy, bricks, score, lives, particles
    paddle = pygame.Rect(WIDTH//2 - PADDLE_W//2, HEIGHT - 45, PADDLE_W, PADDLE_H)
    ball   = pygame.Rect(WIDTH//2 - BALL_R, HEIGHT//2 - BALL_R, BALL_R*2, BALL_R*2)
    ball_vx, ball_vy = 4, -4
    score  = 0
    lives  = 3
    bricks = []
    for row in range(BRICK_ROWS):
        for col in range(BRICK_COLS):
            br = pygame.Rect(col * BRICK_W + 1, row * BRICK_H + 60, BRICK_W - 2, BRICK_H - 2)
            color = BRICK_COLORS[row % len(BRICK_COLORS)]
            bricks.append((br, color))

init_game()

# ── Variables botones menú ──
btn_play  = pygame.Rect(WIDTH//2 - 110, 380, 220, 55)
# Botones pantalla win/lose
btn_retry = pygame.Rect(WIDTH//2 - 130, HEIGHT//2 + 30,  260, 55)
btn_quit  = pygame.Rect(WIDTH//2 - 130, HEIGHT//2 + 105, 260, 55)

# ─────────────────────────────────────────
# PARTÍCULAS DE EXPLOSIÓN AL ROMPER LADRILLO
# ─────────────────────────────────────────
sparks = []
def spawn_sparks(x, y, color):
    for _ in range(12):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 6)
        sparks.append({
            "x": x, "y": y,
            "vx": math.cos(angle)*speed,
            "vy": math.sin(angle)*speed,
            "life": random.randint(15, 30),
            "max_life": 30,
            "color": color,
            "r": random.uniform(2, 5),
        })

def update_sparks():
    for sp in sparks[:]:
        sp["x"] += sp["vx"]
        sp["y"] += sp["vy"]
        sp["vy"] += 0.15
        sp["life"] -= 1
        if sp["life"] <= 0:
            sparks.remove(sp)

def draw_sparks():
    for sp in sparks:
        alpha = int(255 * sp["life"] / sp["max_life"])
        r = int(sp["r"])
        if r < 1: r = 1
        s_s = pygame.Surface((r*2+2, r*2+2), pygame.SRCALPHA)
        pygame.draw.circle(s_s, (*sp["color"], alpha), (r+1, r+1), r)
        screen.blit(s_s, (int(sp["x"])-r, int(sp["y"])-r))

# ─────────────────────────────────────────
# BUCLE PRINCIPAL
# ─────────────────────────────────────────
running = True
while running:
    dt = clock.tick(60) / 1000.0
    bg_time += dt

    mx, my = pygame.mouse.get_pos()

    # ── EVENTOS ──
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if state == STATE_MENU:
                if btn_play.collidepoint(mx, my):
                    init_game()
                    state = STATE_PLAY

            elif state in (STATE_WIN, STATE_LOSE):
                if btn_retry.collidepoint(mx, my):
                    init_game()
                    state = STATE_PLAY
                elif btn_quit.collidepoint(mx, my):
                    state = STATE_MENU

    # ══════════════════════════════════════
    # PANTALLA: MENÚ
    # ══════════════════════════════════════
    if state == STATE_MENU:
        draw_background(bg_time)

        # Título con efecto de parpadeo suave
        pulse_title = int(math.sin(bg_time * 2.5) * 12)

        # "PULSO" — primera línea
        t_color1 = (0, min(255, 200 + pulse_title), 255)
        draw_neon_text(screen, font_big, "PULSO", t_color1, WIDTH//2, 160, glow_radius=4)

        # "NEON" — segunda línea
        t_color2 = (255, max(0, 20 + pulse_title*2), min(255, 147 + pulse_title))
        draw_neon_text(screen, font_big, "NEÓN", t_color2, WIDTH//2, 245, glow_radius=4)

        # Subtítulo
        draw_neon_text(screen, font_small, "ROMPE TODOS LOS BLOQUES",
                       (100, 180, 255), WIDTH//2, 315, glow_radius=1)

        # Botón JUGAR
        draw_neon_button(screen, btn_play, "JUGAR",
                         NEON_GREEN, font_med, bg_time, button_hovered(btn_play))

        # Controles
        draw_neon_text(screen, font_ui, "\"<--\" \"-->\" para mover",
                       (100, 120, 100), WIDTH//2, HEIGHT - 100, glow_radius=0)

    # ══════════════════════════════════════
    # PANTALLA: JUEGO
    # ══════════════════════════════════════
    elif state == STATE_PLAY:
        draw_background(bg_time)

        # ── MOVIMIENTO PALETA ──
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]  and paddle.left > 0:     paddle.x -= 8
        if keys[pygame.K_RIGHT] and paddle.right < WIDTH: paddle.x += 8

        # ── MOVIMIENTO PELOTA ──
        ball.x += ball_vx
        ball.y += ball_vy

        # Paredes
        if ball.left <= 0:
            ball.left = 0; ball_vx = abs(ball_vx)
        if ball.right >= WIDTH:
            ball.right = WIDTH; ball_vx = -abs(ball_vx)
        if ball.top <= 0:
            ball.top = 0; ball_vy = abs(ball_vy)

        # Caída
        if ball.bottom >= HEIGHT:
            lives -= 1
            ball.x, ball.y = WIDTH//2 - BALL_R, HEIGHT//2 - BALL_R
            ball_vx = random.choice([-4, 4])
            ball_vy = -4
            if lives <= 0:
                state = STATE_LOSE

        # ── COLISIÓN PALETA ──
        if ball.colliderect(paddle) and ball_vy > 0:
            ball_vy = -abs(ball_vy)
            # Ángulo según dónde pega en la paleta
            rel = (ball.centerx - paddle.left) / PADDLE_W
            ball_vx = int((rel - 0.5) * 10)
            if ball_vx == 0: ball_vx = 1

        # ── COLISIÓN LADRILLOS ──
        hit_index = ball.collidelist([b[0] for b in bricks])
        if hit_index != -1:
            br, bc = bricks.pop(hit_index)
            spawn_sparks(br.centerx, br.centery, bc)
            ball_vy *= -1
            score += 10
            # Aumentar velocidad cada 50 puntos
            spd = min(9, 4 + score // 80)
            mag = math.sqrt(ball_vx**2 + ball_vy**2)
            if mag > 0:
                ball_vx = int(ball_vx / mag * spd)
                ball_vy = int(ball_vy / mag * spd)
                if ball_vy == 0: ball_vy = -spd

        # Victoria
        if len(bricks) == 0:
            state = STATE_WIN

        update_sparks()

        # ── DIBUJO ──
        # Ladrillos
        for br, bc in bricks:
            # Relleno
            pygame.draw.rect(screen, bc, br, border_radius=5)
            # Brillo interior
            inner = pygame.Rect(br.x+3, br.y+2, br.width-6, br.height//2)
            brillo_s = pygame.Surface((inner.width, inner.height), pygame.SRCALPHA)
            brillo_s.fill((255,255,255,40))
            screen.blit(brillo_s, inner.topleft)
            # Borde blanco neón
            pygame.draw.rect(screen, WHITE, br, 2, border_radius=5)
            # Glow sutil alrededor
            g_s = pygame.Surface((br.width+4, br.height+4), pygame.SRCALPHA)
            pygame.draw.rect(g_s, (*bc, 60), (0,0,br.width+4, br.height+4), border_radius=6)
            screen.blit(g_s, (br.x-2, br.y-2))

        draw_sparks()

        # Paleta con glow
        for g in range(4, 0, -1):
            gs = pygame.Surface((paddle.width+g*4, paddle.height+g*3), pygame.SRCALPHA)
            pygame.draw.rect(gs, (*NEON_BLUE, int(50/g)),
                (0,0,paddle.width+g*4,paddle.height+g*3), border_radius=10)
            screen.blit(gs, (paddle.x-g*2, paddle.y-g))
        pygame.draw.rect(screen, NEON_BLUE, paddle, border_radius=8)
        pygame.draw.rect(screen, WHITE, paddle, 2, border_radius=8)

        # Pelota con glow
        for g in range(4, 0, -1):
            gs = pygame.Surface((BALL_R*2+g*6, BALL_R*2+g*6), pygame.SRCALPHA)
            pygame.draw.ellipse(gs, (*NEON_PINK, int(60/g)),
                (0,0,BALL_R*2+g*6, BALL_R*2+g*6))
            screen.blit(gs, (ball.x-g*3, ball.y-g*3))
        pygame.draw.ellipse(screen, NEON_PINK, ball)
        pygame.draw.ellipse(screen, WHITE, ball, 2)

        # ── UI: SCORE (verde, esquina superior izq) ──
        draw_neon_text(screen, font_ui, f"SCORE: {score}", NEON_GREEN, 90, 22, glow_radius=1)

        # ── UI: VIDAS (esquina inferior izquierda) ──
        corazones = "♥ " * lives + " " * (3 - lives)
        draw_neon_text(screen, font_ui, f"VIDAS: {corazones.strip()}",
                       NEON_PINK, 110, HEIGHT - 22, glow_radius=1)

        # Línea separadora inferior
        pygame.draw.line(screen, (0, 60, 80), (0, HEIGHT - 42), (WIDTH, HEIGHT - 42), 1)

    # ══════════════════════════════════════
    # PANTALLA: VICTORIA
    # ══════════════════════════════════════
    elif state == STATE_WIN:
        draw_background(bg_time)

        pulse = math.sin(bg_time * 3)
        c = (int(100+155*abs(pulse)), 255, int(100+100*abs(pulse)))
        draw_neon_text(screen, font_big,  "¡GANASTE!", c, WIDTH//2, HEIGHT//2 - 110, glow_radius=5)
        draw_neon_text(screen, font_med,  f"PUNTUACIÓN FINAL: {score}",
                       NEON_YELLOW, WIDTH//2, HEIGHT//2 - 25, glow_radius=2)

        draw_neon_button(screen, btn_retry, "JUGAR DE NUEVO",
                         NEON_GREEN,  font_small, bg_time, button_hovered(btn_retry))
        draw_neon_button(screen, btn_quit,  "MENÚ PRINCIPAL",
                         NEON_PINK,   font_small, bg_time, button_hovered(btn_quit))

    # ══════════════════════════════════════
    # PANTALLA: DERROTA
    # ══════════════════════════════════════
    elif state == STATE_LOSE:
        draw_background(bg_time)

        pulse = math.sin(bg_time * 3)
        c = (255, int(20 + 60*abs(pulse)), int(100*abs(pulse)))
        draw_neon_text(screen, font_big,  "GAME OVER", c, WIDTH//2, HEIGHT//2 - 110, glow_radius=5)
        draw_neon_text(screen, font_med,  f"PUNTUACIÓN: {score}",
                       NEON_YELLOW, WIDTH//2, HEIGHT//2 - 25, glow_radius=2)

        draw_neon_button(screen, btn_retry, "JUGAR DE NUEVO",
                         NEON_GREEN,  font_small, bg_time, button_hovered(btn_retry))
        draw_neon_button(screen, btn_quit,  "MENÚ PRINCIPAL",
                         NEON_PINK,   font_small, bg_time, button_hovered(btn_quit))

    pygame.display.flip()

pygame.quit()