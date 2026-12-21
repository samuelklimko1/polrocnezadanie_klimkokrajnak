import random

import pygame

from ui import AGAIN, HOME, draw_button, draw_text


def number_memory_game(screen, title_font, button_font, small_font, score_font):
    clock = pygame.time.Clock()
    page = "ready"
    number = ""
    answer = ""
    level = 1
    best = 0
    visible_until = 0
    feedback_until = 0
    feedback = ""

    def start_round():
        nonlocal number, answer, page, visible_until
        number = str(random.randint(1, 9)) + "".join(str(random.randrange(10)) for _ in range(level - 1))
        answer = ""
        page = "show"
        visible_until = pygame.time.get_ticks() + 1400 + len(number) * 250

    while True:
        now = pygame.time.get_ticks()
        if page == "show" and now >= visible_until:
            page = "input"
        if page == "lost" and now >= feedback_until:
            feedback = ""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if page == "input":
                    if event.key == pygame.K_BACKSPACE:
                        answer = answer[:-1]
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if answer == number:
                            level += 1
                            start_round()
                        else:
                            best = max(best, level - 1)
                            feedback = f"Správne číslo bolo {number}"
                            feedback_until = now + 1400
                            page = "lost"
                    elif event.unicode.isdigit() and len(answer) < len(number):
                        answer += event.unicode
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if HOME.collidepoint(event.pos):
                    return "menu"
                if page in ("ready", "lost") and AGAIN.collidepoint(event.pos):
                    level = 1
                    feedback = ""
                    start_round()
        screen.fill((27, 38, 59))
        draw_text(screen, title_font, "Číselná pamäť", 320, 55)
        draw_button(screen, button_font, HOME, "Domov", (55, 67, 87))
        if page == "ready":
            draw_text(screen, button_font, "Zapamätaj si zobrazené číslo.", 320, 190)
            draw_text(screen, small_font, "Potom ho napíš na klávesnici a stlač Enter.", 320, 235, (198, 213, 235))
            draw_button(screen, button_font, AGAIN, "Začať", (51, 97, 158))
        elif page == "show":
            draw_text(screen, button_font, f"Kolo {level}  •  Zapamätaj si číslo", 320, 125)
            draw_text(screen, score_font, number, 320, 245, (139, 184, 255))
        elif page == "input":
            draw_text(screen, button_font, f"Kolo {level}  •  Zadaj číslo a stlač Enter", 320, 130)
            shown_answer = answer + ("|" if now % 1000 < 600 else "")
            draw_text(screen, score_font, shown_answer or "…", 320, 245, (255, 213, 106))
            draw_text(screen, small_font, "Backspace vymaže poslednú číslicu", 320, 315, (198, 213, 235))
        else:
            draw_text(screen, score_font, str(best), 320, 180, (255, 213, 106))
            draw_text(screen, button_font, "Najdlhšie správne číslo", 320, 235)
            if feedback:
                draw_text(screen, small_font, feedback, 320, 295, (198, 213, 235))
            draw_button(screen, button_font, AGAIN, "Hrať znova", (51, 97, 158))

        pygame.display.flip()
        clock.tick(60)
