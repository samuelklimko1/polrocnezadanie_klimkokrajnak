import math
import random

import pygame

from ui import AGAIN, HOME, draw_button, draw_text

ATTEMPTS = 5
FIELD = pygame.Rect(50, 105, 540, 260)


def draw_attempt(screen, title_font, button_font, page, times):
    draw_text(screen, title_font, "Rýchlosť reakcie", 320, 55)
    attempt = len(times) + 1

    if page == "waiting":
        color = (181, 57, 75)
        heading = "Čakaj na zelenú"
        hint = "Potom klikni na toto pole."
    elif page == "green":
        color = (16, 130, 89)
        heading = "Klikni!"
        hint = ""
    elif page == "early":
        color = (55, 67, 87)
        heading = "Príliš skoro!"
        hint = "Kliknutím zopakuješ pokus."
    else:
        color = (51, 97, 158)
        heading = f"{times[-1]} ms"
        hint = "Kliknutím spustíš ďalší pokus."
        attempt = len(times)

    pygame.draw.rect(screen, color, FIELD, border_radius=8)
    draw_text(screen, title_font, heading, 320, 210 if hint else 235)
    draw_text(screen, button_font, hint, 320, 268)
    draw_text(screen, button_font, f"Pokus {attempt} z {ATTEMPTS}", 460, 412)
    for i in range(ATTEMPTS):
        color = (139, 184, 255) if i < len(times) else (55, 67, 87)
        pygame.draw.rect(screen, color, (330 + i * 54, 444, 44, 7), border_radius=3)


def draw_curve(screen, font, score):
    points = []
    for ms in range(501):
        height = 125 * math.exp(-0.5 * ((ms - 250) / 65) ** 2)
        points.append((70 + ms, 295 - round(height)))

    pygame.draw.polygon(screen, (42, 69, 107), points)
    pygame.draw.lines(screen, (139, 184, 255), False, points, 3)
    pygame.draw.line(screen, (128, 148, 178), (70, 295), (570, 295))
    for ms in [0, 125, 250, 375, 500]:
        label = "500+" if ms == 500 else str(ms)
        draw_text(screen, font, label + " ms", 70 + ms, 316, (198, 213, 235))

    x, y = points[min(score, 500)]
    pygame.draw.line(screen, (255, 213, 106), (x, y), (x, 295), 3)
    pygame.draw.circle(screen, (27, 38, 59), (x, y), 10)
    pygame.draw.circle(screen, (255, 213, 106), (x, y), 7)
    draw_text(screen, font, "Ty", x, y - 23, (255, 213, 106))


def reaction_game(screen, title_font, button_font, small_font, score_font):
    clock = pygame.time.Clock()
    page = "start"
    times = []
    green_at = 0
    start_time = 0
    score = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "menu"

            if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
                continue

            if HOME.collidepoint(event.pos):
                return "menu"
            elif page == "result":
                if AGAIN.collidepoint(event.pos):
                    times = []
                    page = "start"
            elif FIELD.collidepoint(event.pos):
                if page == "waiting":
                    page = "early"
                elif page == "green":
                    times.append(pygame.time.get_ticks() - start_time)
                    if len(times) == ATTEMPTS:
                        score = round(sum(times) / ATTEMPTS)
                        page = "result"
                    else:
                        page = "next"
                elif page in ("early", "next"):
                    page = "start"

        if page == "start":
            green_at = pygame.time.get_ticks() + random.randint(1500, 4000)
            page = "waiting"

        turned_green = page == "waiting" and pygame.time.get_ticks() >= green_at
        if turned_green:
            page = "green"

        screen.fill((27, 38, 59))

        draw_button(screen, button_font, HOME, "Domov", (55, 67, 87))
        if page == "result":
            draw_text(screen, button_font, f"Priemer z {ATTEMPTS} pokusov", 320, 40)
            draw_text(screen, score_font, f"{score} ms", 320, 94, (255, 213, 106))
            draw_curve(screen, small_font, score)
            draw_text(screen, small_font, "Orientačná krivka so stredom 250 ms", 320, 356)
            draw_button(screen, button_font, AGAIN, "Hrať znova", (51, 97, 158))
        else:
            draw_attempt(screen, title_font, button_font, page, times)

        pygame.display.flip()
        if turned_green:
            start_time = pygame.time.get_ticks()
        clock.tick(240 if page == "green" else 60)
