import random

import pygame

from ui import AGAIN, HOME, draw_button, draw_text

TILE_COLOR = (51, 97, 158)
BOARD = [pygame.Rect(125 + col * 130, 110 + row * 90, 110, 72)
         for row in range(3) for col in range(3)]


def sequence_game(screen, title_font, button_font, small_font, score_font):
    """Repeat the growing sequence of highlighted tiles."""
    clock = pygame.time.Clock()
    page = "ready"
    sequence = []
    entered = 0
    shown = 0
    lit_tile = None
    lit_until = 0
    next_flash = 0
    best = 0

    def begin_round():
        nonlocal page, entered, shown, lit_tile, next_flash
        sequence.append(random.randrange(len(BOARD)))
        entered = 0
        shown = 0
        lit_tile = None
        page = "show"
        next_flash = pygame.time.get_ticks() + 450

    while True:
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "menu"
            if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
                continue
            if HOME.collidepoint(event.pos):
                return "menu"
            if page in ("ready", "lost") and AGAIN.collidepoint(event.pos):
                sequence = []
                begin_round()
                continue
            if page == "ready":
                begin_round()
                continue
            if page != "input":
                continue
            tile = next((i for i, rect in enumerate(BOARD) if rect.collidepoint(event.pos)), None)
            if tile is None:
                continue
            if tile != sequence[entered]:
                best = max(best, len(sequence) - 1)
                page = "lost"
                lit_tile = None
            else:
                entered += 1
                if entered == len(sequence):
                    page = "between"
                    next_flash = now + 650

        if page == "show":
            if lit_tile is not None and now >= lit_until:
                lit_tile = None
                next_flash = now + 180
            elif lit_tile is None and now >= next_flash:
                if shown < len(sequence):
                    lit_tile = sequence[shown]
                    shown += 1
                    lit_until = now + 480
                else:
                    page = "input"
        elif page == "between" and now >= next_flash:
            begin_round()

        screen.fill((27, 38, 59))
        draw_button(screen, button_font, HOME, "Domov", (55, 67, 87))
        draw_text(screen, title_font, "Sekvenčná pamäť", 320, 55)
        if page == "ready":
            draw_text(screen, button_font, "Zapamätaj si poradie a zopakuj ho.", 320, 200)
            draw_text(screen, small_font, "Každé kolo pridá jedno políčko.", 320, 240, (198, 213, 235))
            draw_button(screen, button_font, AGAIN, "Začať", (51, 97, 158))
        elif page == "lost":
            draw_text(screen, score_font, str(best), 320, 190, (255, 213, 106))
            draw_text(screen, button_font, "Najdlhšia správna sekvencia", 320, 250)
            draw_button(screen, button_font, AGAIN, "Hrať znova", (51, 97, 158))
        else:
            status = "Sleduj sekvenciu…" if page == "show" else "Tvoj ťah!"
            draw_text(screen, button_font, f"Kolo {len(sequence)}  •  {status}", 320, 88)
            mouse_pos = pygame.mouse.get_pos()
            for i, rect in enumerate(BOARD):
                color = TILE_COLOR
                if page == "input" and rect.collidepoint(mouse_pos):
                    color = (80, 145, 220)
                if i == lit_tile:
                    color = (105, 170, 240)
                pygame.draw.rect(screen, color, rect, border_radius=10)
                if i == lit_tile or (page == "input" and rect.collidepoint(mouse_pos)):
                    pygame.draw.rect(screen, (255, 255, 255), rect, width=3, border_radius=10)

        pygame.display.flip()
        clock.tick(60)
