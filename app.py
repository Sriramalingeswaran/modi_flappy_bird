import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import io
import time
import random
import threading

import pygame
from flask import Flask, Response, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

WIDTH, HEIGHT = 500, 700
GREEN = (50, 180, 80)
DARK_GREEN = (20, 120, 40)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 220, 0)

app = Flask(__name__)

# Pygame runs headlessly on the Python server. The browser receives JPEG frames.
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 35, bold=True)
big_font = pygame.font.SysFont("Arial", 50, bold=True)

image_path = os.path.join(STATIC_DIR, "modi.png")
if not os.path.exists(image_path):
    raise FileNotFoundError("Put modi.png inside the static folder.")
modi = pygame.image.load(image_path).convert_alpha()
modi = pygame.transform.scale(modi, (55, 55))

# Shared state is protected because Flask requests and the game loop use different threads.
lock = threading.RLock()
state = {
    "bird_y": 300.0,
    "bird_velocity": 0.0,
    "score": 0,
    "game_over": False,
    "pipes": [],
    "keys": set(),
    "sound_event": 0,
    "sound_type": "",
    "running": True,
}

GRAVITY = 0.5
JUMP_STRENGTH = -8
PIPE_WIDTH = 80
PIPE_GAP = 190
PIPE_SPEED = 3
BIRD_X = 100

def create_pipe():
    gap_y = random.randint(180, 480)
    state["pipes"].append({"x": WIDTH, "gap_y": gap_y, "passed": False})

def reset_game():
    state["bird_y"] = 300.0
    state["bird_velocity"] = 0.0
    state["score"] = 0
    state["game_over"] = False
    state["pipes"] = []
    create_pipe()
    # Tell the browser to resume its looping background track.
    state["sound_event"] += 1
    state["sound_type"] = "restart"

def collision_check():
    bird_rect = pygame.Rect(BIRD_X + 5, int(state["bird_y"]) + 5, 45, 45)
    if state["bird_y"] < 0 or state["bird_y"] + 55 > HEIGHT:
        return True

    for pipe in state["pipes"]:
        x = int(pipe["x"])
        gap_y = pipe["gap_y"]
        top_pipe = pygame.Rect(x, 0, PIPE_WIDTH, gap_y - PIPE_GAP // 2)
        bottom_pipe = pygame.Rect(
            x, gap_y + PIPE_GAP // 2, PIPE_WIDTH,
            HEIGHT - (gap_y + PIPE_GAP // 2)
        )
        if bird_rect.colliderect(top_pipe) or bird_rect.colliderect(bottom_pipe):
            return True
    return False

def draw_frame():
    screen.fill(GREEN)

    for pipe in state["pipes"]:
        x = int(pipe["x"])
        gap_y = pipe["gap_y"]
        pygame.draw.rect(screen, DARK_GREEN, (x, 0, PIPE_WIDTH, gap_y - PIPE_GAP // 2))
        pygame.draw.rect(
            screen, DARK_GREEN,
            (x, gap_y + PIPE_GAP // 2, PIPE_WIDTH,
             HEIGHT - (gap_y + PIPE_GAP // 2))
        )

    screen.blit(modi, (BIRD_X, int(state["bird_y"])))
    score_text = font.render(f"Score: {state['score']}", True, WHITE)
    screen.blit(score_text, (15, 15))

    if state["game_over"]:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(170)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        items = [
            (big_font.render("GAME OVER!", True, YELLOW), 250),
            (font.render(f"Score: {state['score']}", True, WHITE), 330),
            (font.render("Press R to Restart", True, WHITE), 400),
        ]
        for surface, y in items:
            screen.blit(surface, (WIDTH // 2 - surface.get_width() // 2, y))

    pygame.display.flip()

def game_loop():
    while state["running"]:
        with lock:
            if not state["game_over"]:
                if "space" in state["keys"]:
                    state["bird_velocity"] = JUMP_STRENGTH
                    state["keys"].discard("space")

                state["bird_velocity"] += GRAVITY
                state["bird_y"] += state["bird_velocity"]

                for pipe in state["pipes"]:
                    pipe["x"] -= PIPE_SPEED
                    if not pipe["passed"] and pipe["x"] + PIPE_WIDTH < BIRD_X:
                        state["score"] += 1
                        pipe["passed"] = True

                state["pipes"] = [p for p in state["pipes"] if p["x"] > -PIPE_WIDTH]

                if not state["pipes"] or state["pipes"][-1]["x"] < WIDTH - 230:
                    create_pipe()

                if collision_check():
                    state["game_over"] = True
                    state["sound_event"] += 1
                    state["sound_type"] = "crash"

            if "r" in state["keys"] and state["game_over"]:
                reset_game()
                state["keys"].discard("r")

            draw_frame()
        clock.tick(60)

def frame_generator():
    while True:
        with lock:
            frame = pygame.image.tostring(screen, "RGB")
        # Encode each frame as JPEG for the browser's MJPEG image stream.
        surface = pygame.image.fromstring(frame, (WIDTH, HEIGHT), "RGB")
        buffer = io.BytesIO()
        pygame.image.save(surface, buffer, "game.jpg")
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" +
               buffer.getvalue() + b"\r\n")
        time.sleep(1 / 30)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/frame")
def video_feed():
    return Response(frame_generator(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/key", methods=["POST"])
def key_input():
    data = request.get_json(silent=True) or {}
    key = data.get("key")
    action = data.get("action")
    if key not in ("space", "r"):
        return jsonify(ok=False), 400
    with lock:
        if action == "down":
            state["keys"].add(key)
        elif action == "up":
            state["keys"].discard(key)
    return jsonify(ok=True)

@app.route("/state")
def game_state():
    with lock:
        return jsonify(
            score=state["score"],
            game_over=state["game_over"],
            sound_event=state["sound_event"],
            sound_type=state["sound_type"],
        )

if __name__ == "__main__":
    create_pipe()
    thread = threading.Thread(target=game_loop, daemon=True)
    thread.start()
    port = int(os.environ.get("PORT", "5000"))
    print(f"Starting Flask server on port {port}")
    app.run(host="0.0.0.0", port=port, threaded=True, use_reloader=False)
