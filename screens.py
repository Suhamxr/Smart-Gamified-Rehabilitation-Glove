import pygame

pygame.font.init()

# SCREEN DIMENSIONS
SCREEN = WIDTH, HEIGHT = 288, 512

TILE_WIDTH = WIDTH // 4

# COLORS
PINK_PALETTE = [
    (250, 218, 221),  # Light pink
    (245, 194, 199),  # Rose pink
    (245, 226, 202),  # Cream
    (215, 184, 153),  # Light brown
    (139, 94, 60),    # Dark brown
    (225, 160, 170)   # Dark pink
]

LIGHT_PINK = PINK_PALETTE[0]
ROSE_PINK = PINK_PALETTE[1]
CREAM = PINK_PALETTE[2]
LIGHT_BROWN = PINK_PALETTE[3]
DARK_BROWN = PINK_PALETTE[4]
DARK_PINK = PINK_PALETTE[5]

FINGER_LABELS = ["Middle", "Index", "Middle", "Index"]


# FONTS
font = pygame.font.SysFont("arialrounded", 23)
key_font = pygame.font.SysFont("arialrounded", 15, bold=True)


def draw_start(win, start_button, calibrating):

    # TITLE
    title = key_font.render("Gamified Hand Mobility Therapy", True, DARK_BROWN)
    win.blit(title, title.get_rect(center=(144, 100)))

    subtitle = font.render("Piano Tiles", True, DARK_BROWN)
    win.blit(subtitle, subtitle.get_rect(center=(144, 135)))
   

    # START BUTTON
    pygame.draw.rect(win, DARK_PINK, start_button)
    pygame.draw.rect(win, DARK_BROWN, start_button, 4)

    # BUTTON TEXT
    if calibrating:
        text = "Hold Still"
    else:
        text = "START"

    button_text = font.render(text, True, DARK_BROWN)

    win.blit(button_text, button_text.get_rect(center=start_button.center))

    # INSTRUCTIONS
    win.blit(key_font.render("Tilt wrist to switch lanes", True, DARK_BROWN), (40, 340))
    win.blit(key_font.render("Bend finger to hit tiles", True, DARK_BROWN), (50, 370))
    win.blit(key_font.render("Press C to recalibrate", True, DARK_BROWN), (55, 400))


def draw_history(win, history, scroll):

    win.fill(CREAM)

    title = font.render("Session History", True, DARK_BROWN)
    win.blit(title, (55, 30))

    y = 80

    for session in history[scroll:scroll + 10]:

        session_id, overall, index, middle = session

        text = key_font.render(
            f"{session_id}. All: {overall}%  Ind: {index}%  Mid: {middle}%",
            True, DARK_BROWN
        )

        win.blit(text, (10, y))
        y += 35

    win.blit(key_font.render("ESC to go back", True, DARK_BROWN), (80, 460))


def draw_results(win, history_button, score, total_tiles, accuracy,
                 index_accuracy, middle_accuracy, longest_streak):

    win.fill(CREAM)

    win.blit(font.render("Session Results", True, DARK_BROWN), (45, 80))

    win.blit(key_font.render(f"Score: {score}/{total_tiles}", True, DARK_BROWN), (40, 150))

    win.blit(key_font.render(f"Overall Accuracy: {accuracy}%", True, DARK_BROWN), (40, 190))

    win.blit(key_font.render(f"Index Accuracy: {index_accuracy}%", True, DARK_BROWN), (40, 230))

    win.blit(key_font.render(f"Middle Accuracy: {middle_accuracy}%", True, DARK_BROWN), (40, 270))

    win.blit(key_font.render(f"Longest Streak: {longest_streak}", True, DARK_BROWN), (40, 310))


    # VIEW HISTORY BUTTON
    pygame.draw.rect(win, DARK_PINK, history_button)
    pygame.draw.rect(win, DARK_BROWN, history_button, 3)

    history_text = key_font.render(
        "VIEW HISTORY", True, DARK_BROWN
    )

    win.blit(
        history_text,
        history_text.get_rect(center=history_button.center)
    )



def draw_lanes(win, active_side):

    # HIGHLIGHT ACTIVE LANES
    if active_side == "LEFT":

        pygame.draw.rect(
            win,
            LIGHT_PINK,
            (0, 0, WIDTH // 2, HEIGHT)
        )

    elif active_side == "RIGHT":

        pygame.draw.rect(
            win,
            LIGHT_PINK,
            (WIDTH // 2, 0, WIDTH // 2, HEIGHT)
        )


    # CENTRE DIVIDING LINE
    pygame.draw.line(
        win,
        LIGHT_BROWN,
        (WIDTH // 2, 0),
        (WIDTH // 2, HEIGHT),
        2
    )


def draw_game_info(win, active_side, score, missed_message, missed_time, HIT_LINE_Y):

    # DRAW HIT LINE
    pygame.draw.line(
        win,
        DARK_BROWN,
        (0, HIT_LINE_Y),
        (WIDTH, HIT_LINE_Y),
        5
    )


    # DISPLAY FINGER AND KEYBOARD LABELS
    for i in range(4):

        # CENTRE OF EACH LANE
        centre_x = i * TILE_WIDTH + TILE_WIDTH // 2

        # CHECK WHETHER LANE IS ACTIVE
        if (active_side == "LEFT" and i < 2) or \
           (active_side == "RIGHT" and i >= 2):

            text_color = DARK_BROWN
            background_color = LIGHT_PINK

        else:

            text_color = LIGHT_BROWN
            background_color = CREAM

        # BACKGROUND FOR LABELS
        pygame.draw.rect(
            win,
            background_color,
            (i * TILE_WIDTH, HEIGHT - 60, TILE_WIDTH, 60)
        )

        # FINGER NAME
        finger_text = key_font.render(
            FINGER_LABELS[i],
            True,
            text_color
        )

        finger_rect = finger_text.get_rect(
            center=(centre_x, HEIGHT - 30)
        )

        win.blit(finger_text, finger_rect)



    # DISPLAY SCORE
    score_text = font.render(
        f"Score: {score}",
        True,
        DARK_BROWN
    )

    win.blit(score_text, (10, 10))


    # DISPLAY MISSED MESSAGE
    if missed_message and pygame.time.get_ticks() - missed_time < 1000:

        missed_text = font.render(missed_message, True, DARK_BROWN)
        win.blit(missed_text, missed_text.get_rect(center=(144, 65)))
