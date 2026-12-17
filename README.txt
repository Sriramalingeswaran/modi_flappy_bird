MODI FLAPPY BIRD — Flask + Pygame browser version

1. Install dependencies:
   python -m pip install flask pygame

2. Copy your existing image and audio files into the static folder:
   static/modi.png
   static/background.mp3
   static/modi_meme.mp3

3. Start the server from this folder:
   python app.py

4. Open Chrome:
   http://127.0.0.1:5000

5. Click "Start game audio" once (browser autoplay policy), then use SPACE or click
   the game to fly. Press R after a crash to restart.

Notes:
- Game physics, collision, scoring, and rendering are executed in Python/Pygame.
- Flask streams the Pygame screen to the browser as JPEG frames.
- Browser audio plays in Chrome. The background loops; the crash sound plays once.
- This is for localhost on your own computer. To access it from other devices,
  the host/network/firewall settings need to be configured separately.
