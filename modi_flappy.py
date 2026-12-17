
import pygame
import random
import sys
import os

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Screen settings
WIDTH = 500
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Modi Flappy Bird 😂")

clock = pygame.time.Clock()

# Colors
GREEN = (50, 180, 80)
DARK_GREEN = (20, 120, 40)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 220, 0)

# Fonts
font = pygame.font.SysFont("Arial", 35, bold=True)
big_font = pygame.font.SysFont("Arial", 50, bold=True)

# --------------------------------
# LOAD IMAGES
# --------------------------------

if not os.path.exists("modi.png"):
    print("Error: modi.png not found!")
    pygame.quit()
    sys.exit()

modi = pygame.image.load("modi.png").convert_alpha()
modi = pygame.transform.scale(modi, (55, 55))

# --------------------------------
# LOAD AUDIO
# --------------------------------

# Background music
if not os.path.exists("background.mp3"):
    print("Error: background.mp3 not found!")
    pygame.quit()
    sys.exit()

pygame.mixer.music.load("background.mp3")
pygame.mixer.music.set_volume(0.4)

# Crash meme
crash_sound = None

if os.path.exists("modi_meme.mp3"):
    crash_sound = pygame.mixer.Sound("modi_meme.mp3")
    crash_sound.set_volume(1.0)
else:
    print("Warning: modi_meme.mp3 not found!")

# --------------------------------
# GAME VARIABLES
# --------------------------------

bird_x = 100
bird_y = 300
bird_velocity = 0

gravity = 0.5
jump_strength = -8

pipe_width = 80
pipe_gap = 190
pipe_speed = 3

score = 0

game_over = False
sound_played = False

pipes = []


# --------------------------------
# CREATE PIPE
# --------------------------------

def create_pipe():

    gap_y = random.randint(180, 480)

    pipes.append({
        "x": WIDTH,
        "gap_y": gap_y,
        "passed": False
    })


# --------------------------------
# RESET GAME
# --------------------------------

def reset_game():

    global bird_y, bird_velocity
    global score, game_over, sound_played
    global pipes

    bird_y = 300
    bird_velocity = 0

    score = 0

    game_over = False
    sound_played = False

    pipes = []

    create_pipe()

    # Restart background music infinitely
    pygame.mixer.music.play(-1)


# --------------------------------
# DRAW BIRD
# --------------------------------

def draw_bird():

    screen.blit(modi, (bird_x, int(bird_y)))


# --------------------------------
# DRAW PIPES
# --------------------------------

def draw_pipes():

    for pipe in pipes:

        x = pipe["x"]
        gap_y = pipe["gap_y"]

        # Top pipe
        pygame.draw.rect(
            screen,
            DARK_GREEN,
            (x, 0, pipe_width, gap_y - pipe_gap // 2)
        )

        # Bottom pipe
        pygame.draw.rect(
            screen,
            DARK_GREEN,
            (
                x,
                gap_y + pipe_gap // 2,
                pipe_width,
                HEIGHT - gap_y
            )
        )


# --------------------------------
# COLLISION DETECTION
# --------------------------------

def collision_check():

    bird_rect = pygame.Rect(
        bird_x + 5,
        int(bird_y) + 5,
        45,
        45
    )

    # Ground and ceiling collision
    if bird_y < 0 or bird_y + 55 > HEIGHT:
        return True

    # Pipe collision
    for pipe in pipes:

        x = pipe["x"]
        gap_y = pipe["gap_y"]

        top_pipe = pygame.Rect(
            x,
            0,
            pipe_width,
            gap_y - pipe_gap // 2
        )

        bottom_pipe = pygame.Rect(
            x,
            gap_y + pipe_gap // 2,
            pipe_width,
            HEIGHT - gap_y
        )

        if bird_rect.colliderect(top_pipe):
            return True

        if bird_rect.colliderect(bottom_pipe):
            return True

    return False


# --------------------------------
# START GAME
# --------------------------------

create_pipe()

# Start background music in infinite loop
pygame.mixer.music.play(-1)


# --------------------------------
# MAIN GAME LOOP
# --------------------------------

running = True

while running:

    clock.tick(60)

    # Background
    screen.fill(GREEN)

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.KEYDOWN:

            # Jump
            if event.key == pygame.K_SPACE and not game_over:

                bird_velocity = jump_strength

            # Restart
            if event.key == pygame.K_r and game_over:

                reset_game()

    # --------------------------------
    # GAME LOGIC
    # --------------------------------

    if not game_over:

        # Bird gravity
        bird_velocity += gravity
        bird_y += bird_velocity

        # Move pipes
        for pipe in pipes:

            pipe["x"] -= pipe_speed

            # Increase score
            if (
                not pipe["passed"]
                and pipe["x"] + pipe_width < bird_x
            ):

                score += 1
                pipe["passed"] = True

        # Remove old pipes
        pipes = [
            pipe for pipe in pipes
            if pipe["x"] > -pipe_width
        ]

        # Generate new pipes
        if len(pipes) == 0 or pipes[-1]["x"] < WIDTH - 230:

            create_pipe()

        # --------------------------------
        # CHECK COLLISION
        # --------------------------------

        if collision_check():

            game_over = True

            if not sound_played:

                # Stop background music
                pygame.mixer.music.stop()

                # Play crash meme exactly once
                if crash_sound:
                    crash_sound.play(loops=0)

                sound_played = True

    # --------------------------------
    # DRAW GAME
    # --------------------------------

    draw_pipes()
    draw_bird()

    # Score display
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    screen.blit(score_text, (15, 15))

    # --------------------------------
    # GAME OVER SCREEN
    # --------------------------------

    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(170)
        overlay.fill(BLACK)

        screen.blit(overlay, (0, 0))

        game_over_text = big_font.render(
            "GAME OVER!",
            True,
            YELLOW
        )

        final_score = font.render(
            f"Score: {score}",
            True,
            WHITE
        )

        restart_text = font.render(
            "Press R to Restart",
            True,
            WHITE
        )

        screen.blit(
            game_over_text,
            (
                WIDTH // 2 - game_over_text.get_width() // 2,
                250
            )
        )

        screen.blit(
            final_score,
            (
                WIDTH // 2 - final_score.get_width() // 2,
                330
            )
        )

        screen.blit(
            restart_text,
            (
                WIDTH // 2 - restart_text.get_width() // 2,
                400
            )
        )

    pygame.display.update()


# --------------------------------
# EXIT GAME
# --------------------------------

pygame.quit()
sys.exit()
