import math
import random

import pygame

ATTEMPTS = 5
FIELD = pygame.Rect(50, 105, 540, 260)
HOME = pygame.Rect(50, 395, 260, 60)
AGAIN = pygame.Rect(330, 395, 260, 60)
LIMITS = {
    15: pygame.Rect(345, 98, 79, 38),
    30: pygame.Rect(428, 98, 79, 38),
    60: pygame.Rect(511, 98, 79, 38)
}
WORDS = """
dom voda mesto cesta strom vietor more les hora svetlo slnko rieka most
okno kniha pero list vlak pole auto oblak telefon hudba obraz
pes macka ryba ruka hlas zem leto zima jar jesen dnes zajtra teraz potom
spolu dobre skoro znova pomaly rychlo hore dole tam kde ako preco
ked ale aj tak len pod nad pre bez cez pri pred od po na do medzi
som si je sme ste bude bola mal vie ide chce vidi robi moze hra cas
""".split()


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


def count_wpm(words, typed, seconds):
    correct = 0
    for i in range(len(typed) - 1):
        if typed[i] == words[i]:
            correct += len(words[i]) + 1

    last = len(typed) - 1
    if words[last].startswith(typed[last]):
        correct += len(typed[last])

    return round(correct / 5 * 60 / seconds)


def draw_words(screen, font, words, typed):
    active = len(typed) - 1
    x = 50
    row = 0
    first_row = 0
    positions = []

    for i in range(len(words)):
        width = len(words[i]) * 18
        if i <= active:
            width = max(width, len(typed[i]) * 18)
        if x + width > 590:
            row += 1
            x = 50
        if i == active and row > 0:
            first_row = row - 1
        positions.append((x, row))
        x += width + 18

    red = (255, 105, 121)
    for i in range(len(words)):
        x, row = positions[i]
        if row < first_row or row > first_row + 2:
            continue

        y = 199 + (row - first_row) * 50
        word = words[i]
        answer = ""
        if i <= active:
            answer = typed[i]

        for j in range(len(word)):
            color = (139, 158, 187)
            if j < len(answer):
                if answer[j] == word[j]:
                    color = "white"
                else:
                    color = red
            elif i < active:
                color = red
            draw_text(screen, font, word[j], x + 9 + j * 18, y, color)

        for j in range(len(word), len(answer)):
            draw_text(screen, font, answer[j], x + 9 + j * 18, y, red)
        if i < active and answer != word:
            pygame.draw.line(screen, red, (x, y + 18), (x + len(word) * 18, y + 18), 2)

        if i == active:
            cursor = x + len(answer) * 18
            if typed != [""] or pygame.time.get_ticks() % 1000 < 650:
                pygame.draw.rect(screen, (255, 213, 106), (cursor, y - 15, 2, 31))


def typing_game(screen, title, font, small, big):
    clock = pygame.time.Clock()
    seconds = 30
    restart = True
    gold = (255, 213, 106)
    muted = (139, 158, 187)

    while True:
        if restart:
            words = random.sample(WORDS, 40)
            typed = [""]
            start = None
            hits = 0
            total = 0
            restart = False

        now = pygame.time.get_ticks()
        remaining = seconds * 1000
        if start is not None:
            remaining -= now - start

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if HOME.collidepoint(event.pos):
                    return "menu"
                if AGAIN.collidepoint(event.pos):
                    restart = True
                for limit in LIMITS:
                    if LIMITS[limit].collidepoint(event.pos):
                        seconds = limit
                        restart = True

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_TAB:
                    restart = True
                if event.key == pygame.K_BACKSPACE and remaining > 0:
                    if typed[-1] != "":
                        typed[-1] = typed[-1][:-1]
                    elif len(typed) > 1:
                        typed.pop()

            if event.type == pygame.TEXTINPUT and remaining > 0:
                for letter in event.text:
                    i = len(typed) - 1
                    if letter == " " and typed[i] == "":
                        continue
                    if start is None:
                        start = now

                    total += 1
                    if letter == " ":
                        if len(typed[i]) == len(words[i]):
                            hits += 1
                        typed.append("")
                        if len(words) - len(typed) < 40:
                            words.extend(random.sample(WORDS, 20))
                    else:
                        j = len(typed[i])
                        if j < len(words[i]) and letter == words[i][j]:
                            hits += 1
                        if j < 24:
                            typed[i] += letter

        if restart:
            continue

        screen.fill((27, 38, 59))
        draw_text(screen, title, "Rýchlosť písania", 320, 52)
        draw_button(screen, font, HOME, "Domov", (55, 67, 87))
        draw_button(screen, font, AGAIN, "Hrať znova", (51, 97, 158))
        for limit in LIMITS:
            color = (55, 67, 87)
            if limit == seconds:
                color = (51, 97, 158)
            draw_button(screen, small, LIMITS[limit], f"{limit} s", color)

        if remaining > 0:
            time_left = math.ceil(remaining / 1000)
            draw_text(screen, font, f"{time_left} s", 85, 117, gold)
            width = round(540 * remaining / (seconds * 1000))
            pygame.draw.rect(screen, (55, 67, 87), (50, 152, 540, 3))
            pygame.draw.rect(screen, gold, (50, 152, width, 3))
            draw_words(screen, font, words, typed)
            hint = "Začni písať bez diakritiky   •   Medzera potvrdí slovo"
            if start is not None:
                hint = "Backspace na opravu   •   Tab na nový test"
        else:
            wpm = count_wpm(words, typed, seconds)
            accuracy = round(hits / total * 100)
            draw_text(screen, font, "Výsledok", 115, 117, gold)
            draw_text(screen, big, str(wpm), 185, 218, gold)
            draw_text(screen, big, f"{accuracy} %", 455, 218)
            draw_text(screen, small, "Slov za minútu (WPM)", 185, 270, muted)
            draw_text(screen, small, "Presnosť", 455, 270, muted)
            hint = f"Správne údery {hits} z {total}   •   Tab na nový test"

        draw_text(screen, small, hint, 320, 357, muted)
        pygame.display.flip()
        clock.tick(60)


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
                elif selected == "Rýchlosť písania":
                    selected = None
                    page = typing_game(screen, title_font, button_font, small_font, score_font)
                    if page == "quit":
                        pygame.quit()
                        return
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
        if turned_green:
            start_time = pygame.time.get_ticks()
        clock.tick(240 if page == "green" else 60)


if __name__ == "__main__":
    main()