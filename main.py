import math
import random

import pygame

ATTEMPTS = 5
FIELD = pygame.Rect(50, 105, 540, 260)
HOME = pygame.Rect(50, 395, 260, 60)
AGAIN = pygame.Rect(330, 395, 260, 60)


def draw_text(screen, font, text, x, y, color="white"):
    label = font.render(text, True, color)
    screen.blit(label, label.get_rect(center=(x, y)))


def draw_button(screen, font, rect, text, color):
    if rect.collidepoint(pygame.mouse.get_pos()):
        color = (80, 110, 150)
    pygame.draw.rect(screen, color, rect, border_radius=8)
    draw_text(screen, font, text, rect.centerx, rect.centery)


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
    # Stred zvonovej krivky je 250 ms, číslo 65 určuje jej šírku.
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

    # Dlhšie časy patria do posledného bodu 500+ ms.
    x, y = points[min(score, 500)]
    pygame.draw.line(screen, (255, 213, 106), (x, y), (x, 295), 3)
    pygame.draw.circle(screen, (27, 38, 59), (x, y), 10)
    pygame.draw.circle(screen, (255, 213, 106), (x, y), 7)
    draw_text(screen, font, "Ty", x, y - 23, (255, 213, 106))


def main():
    pygame.init()
    screen = pygame.display.set_mode((640, 500))
    pygame.display.set_caption("Human benchmark - Klimko, Krajňák")
    clock = pygame.time.Clock()

    title_font = pygame.font.Font("Poppins-Bold.ttf", 40)
    button_font = pygame.font.Font("Poppins-Medium.ttf", 24)
    small_font = pygame.font.Font("Poppins-Medium.ttf", 17)
    score_font = pygame.font.Font("Poppins-Bold.ttf", 54)

    buttons = [
        ("Rýchlosť reakcie", "images/reaction.png", pygame.Rect(50, 105, 260, 165)),
        ("Rýchlosť písania", "images/typing.png", pygame.Rect(330, 105, 260, 165)),
        ("Číselná pamäť", "images/number.png", pygame.Rect(50, 290, 260, 165)),
        ("Sekvenčná pamäť", "images/sequence.png", pygame.Rect(330, 290, 260, 165)),
    ]

    icons = {}

    for name, icon, rect in buttons:
        image = pygame.image.load(icon).convert_alpha()
        icons[name] = pygame.transform.smoothscale(image, (64, 64))

    selected = None
    page = "menu"
    times = []
    green_at = 0
    start_time = 0
    score = 0

    while True:
        for event in pygame.event.get():
            window_closed = event.type == pygame.QUIT
            escape_pressed = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE

            if window_closed or (escape_pressed and page == "menu"):
                pygame.quit()
                return

            if escape_pressed:
                page = "menu"

            if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
                continue

            if page == "menu":
                for name, icon, rect in buttons:
                    if rect.collidepoint(event.pos):
                        selected = name
                if selected == "Rýchlosť reakcie":
                    selected = None
                    times = []
                    page = "start"
            elif HOME.collidepoint(event.pos):
                page = "menu"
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

        if page == "menu":
            draw_text(screen, title_font, "Human benchmark", 320, 55)
            for name, icon, rect in buttons:
                color = (55, 67, 87)
                if rect.collidepoint(pygame.mouse.get_pos()):
                    color = (80, 95, 120)
                if name == selected:
                    color = (51, 97, 158)

                pygame.draw.rect(screen, color, rect, border_radius=8)
                image = icons[name]
                screen.blit(image, image.get_rect(center=(rect.centerx, rect.y + 60)))
                draw_text(screen, button_font, name, rect.centerx, rect.y + 120)
        else:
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
        # Čas meriame až od zobrazenia zeleného poľa.
        if turned_green:
            start_time = pygame.time.get_ticks()
        clock.tick(240 if page == "green" else 60)


if __name__ == "__main__":
    main()
