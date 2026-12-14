import math
import random

import pygame

from ui import AGAIN, HOME, draw_button, draw_text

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
