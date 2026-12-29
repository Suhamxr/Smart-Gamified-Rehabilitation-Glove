import random
import pygame
from objects import Tile
import serial  # Communicate through serial connection
import sys
import pandas as pd
import joblib
import database
import screens
from screens import SCREEN, WIDTH, HEIGHT, TILE_WIDTH, CREAM

pygame.init()

if len(sys.argv) < 2:
    print("Usage: py main.py <COM_PORT>")
    print("Ex: py main.py COM3")
    sys.exit()

arduino = serial.Serial(
    port=sys.argv[1],
    baudrate=115200,
    timeout=0
)

print("Connected to:", arduino.port)


TILE_HEIGHT = 130
TILE_GAP = 100


info = pygame.display.Info()
width = info.current_w
height = info.current_h

if width >= height:
    win = pygame.display.set_mode(SCREEN)
else:
    win = pygame.display.set_mode(
        SCREEN, pygame.SCALED | pygame.FULLSCREEN
    )


# CLOCK
clock = pygame.time.Clock()
FPS = 30

FINGER_NAMES = ["Middle", "Index", "Middle", "Index"]


# HIT DETECTION
HIT_LINE_Y = HEIGHT - 90
HIT_TOLERANCE = 90


# CREATE INITIAL TILE
tile_group = pygame.sprite.Group()

x = random.randint(0, 3)

t = Tile(x * TILE_WIDTH, -TILE_HEIGHT, win)

tile_group.add(t)


# GAME VARIABLES
speed = 4
score = 0
num_tile = 1

missed_message = ""
missed_time = 0

# ACTIVE LANE SELECTION
active_side = "LEFT"

# STORE INCOMPLETE SERIAL MESSAGES
serial_buffer = b""

# SESSION STATISTICS
SESSION_LENGTH = 25

total_tiles = 0

index_hits = 0
index_total = 0

middle_hits = 0
middle_total = 0

current_streak = 0
longest_streak = 0



# CHECK IF TILE IS HIT
def try_hit(chosen_lane):

    global score, total_tiles
    global index_hits, index_total
    global middle_hits, middle_total
    global current_streak, longest_streak

    for tile in tile_group:

        tile_lane = tile.rect.x // TILE_WIDTH

        distance_from_line = abs(tile.rect.centery - HIT_LINE_Y)

        correct_lane = tile_lane == chosen_lane
        correct_time = distance_from_line <= HIT_TOLERANCE

        if correct_lane:
            print("Finger:", FINGER_NAMES[chosen_lane])
          

        if correct_lane and correct_time:

            tile.kill()

            score += 1
            total_tiles += 1

            # UPDATE STREAK
            current_streak += 1
            longest_streak = max(longest_streak, current_streak)

            # MIDDLE FINGER
            if tile_lane in [0, 2]:
                middle_hits += 1
                middle_total += 1
            # INDEX FINGER
            elif tile_lane in [1, 3]:
                index_hits += 1
                index_total += 1


            print(FINGER_NAMES[chosen_lane], "tile pressed")

            return

def calculate_accuracy(hits, total):

    if total == 0:
        return 0

    return round((hits / total) * 100, 1)




# START SCREEN
start_screen = True
calibrating = False

start_button = pygame.Rect(64, 230, 160, 60)

while start_screen:

    win.fill(CREAM)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            arduino.close()
            pygame.quit()
            sys.exit()

        # CLICK START
        if event.type == pygame.MOUSEBUTTONDOWN:

            if start_button.collidepoint(event.pos) and not calibrating:

                arduino.write(b'c')
                calibrating = True

    # WAIT FOR CALIBRATION
    if arduino.in_waiting > 0:
        serial_buffer += arduino.read(arduino.in_waiting)

    while b'\n' in serial_buffer:

        line, serial_buffer = serial_buffer.split(b'\n', 1)

        if line.strip() == b"GAME_READY" and calibrating:
            start_screen = False

    screens.draw_start(win, start_button, calibrating)

    pygame.display.update()
    clock.tick(FPS)


# LOAD MACHINE LEARNING MODEL
model = joblib.load("machine_learning/gesture_model.joblib")
previous_gesture = "Rest"

# MAIN GAME LOOP
show_results = False

history_button = pygame.Rect(54, 350, 180, 45)

show_history = False
history = database.get_history()
scroll = 0

run = True

while run:

    # HISTORY SCREEN
    if show_history:

        screens.draw_history(win, history, scroll)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                run = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    show_history = False

            elif event.type == pygame.MOUSEWHEEL:
                scroll = max(0, min(scroll - event.y, len(history) - 10))

        pygame.display.update()
        clock.tick(FPS)
        continue

    # SESSION RESULTS
    if total_tiles >= SESSION_LENGTH or show_results:

        accuracy = calculate_accuracy(score, total_tiles)
        index_accuracy = calculate_accuracy(index_hits, index_total)
        middle_accuracy = calculate_accuracy(middle_hits, middle_total)

        screens.draw_results(win, history_button, score, total_tiles, accuracy,
                             index_accuracy, middle_accuracy, longest_streak)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and history_button.collidepoint(event.pos):
                    show_history = True

        clock.tick(FPS)
        continue
    
    
    win.fill(CREAM)

        # KEYBOARD INPUT
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            show_results = True

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE or event.key == pygame.K_g:
                show_results = True

            elif event.key == pygame.K_c:
                arduino.write(b'c')
                print("Recalibrating... Hold hand still")

    if show_results:
        continue


    # RECEIVE SENSOR DATA FROM ARDUINO
    if arduino.in_waiting > 0:
        serial_buffer += arduino.read(arduino.in_waiting)

    while b'\n' in serial_buffer:

        line, serial_buffer = serial_buffer.split(b'\n', 1)

        sensor_message = line.decode(errors="ignore").strip()

        values = sensor_message.split(",")

        if len(values) == 3 and all(v.isdigit() for v in values):

            index_value = int(values[0])
            middle_value = int(values[1])
            lane_offset = int(values[2])

            # WRIST POSITION
            if lane_offset == 0:
                active_side = "LEFT"
            else:
                active_side = "RIGHT"

            # MACHINE LEARNING INPUT
            X = pd.DataFrame(
                [[index_value, middle_value]],
                columns=["index_value", "middle_value"]
            )

            # PREDICT GESTURE
            gesture = model.predict(X)[0]

            # DETECT NEW FINGER BENDS
            if gesture != previous_gesture:

                print("Gesture:", gesture)

                if gesture in ["Middle", "Both"]:
                    if previous_gesture not in ["Middle", "Both"]:
                        try_hit(lane_offset)

                if gesture in ["Index", "Both"]:
                    if previous_gesture not in ["Index", "Both"]:
                        try_hit(1 + lane_offset)

                previous_gesture = gesture


    screens.draw_lanes(win, active_side)

    # UPDATE TILES
    for tile in tile_group:

        tile.update(speed)

        # CHECK FOR MISSED TILES
        if tile.rect.centery > HIT_LINE_Y + HIT_TOLERANCE:

            tile_lane = tile.rect.x // TILE_WIDTH

            missed_finger = FINGER_NAMES[tile_lane]

             # UPDATE STATISTICS
            total_tiles += 1
            current_streak = 0

            # MIDDLE FINGER MISSED
            if tile_lane in [0, 2]:
                middle_total += 1

            # INDEX FINGER MISSED
            elif tile_lane in [1, 3]:
                index_total += 1
            
        
            print(missed_finger, "finger missed!")

            missed_message = f"{missed_finger} Finger Missed!"

            missed_time = pygame.time.get_ticks()

            tile.kill()


    # CREATE NEW TILES
    if len(tile_group) == 0:

        x = random.randint(0, 3)
        new_tile = Tile(x * TILE_WIDTH, -TILE_HEIGHT, win)

        tile_group.add(new_tile)

    else:

        last_tile = tile_group.sprites()[-1]

        if last_tile.rect.top >= TILE_GAP:

            x = random.randint(0, 3)

            y = last_tile.rect.top - TILE_HEIGHT - TILE_GAP

            new_tile = Tile(x * TILE_WIDTH, y, win)

            tile_group.add(new_tile)

            num_tile += 1


    screens.draw_game_info(win, active_side, score, missed_message, missed_time, HIT_LINE_Y)

    clock.tick(FPS)

    pygame.display.update()


if total_tiles > 0:
    database.save_session(score, total_tiles, index_hits, index_total, middle_hits, middle_total, longest_streak)

database.conn.close()
arduino.close()
pygame.quit()
