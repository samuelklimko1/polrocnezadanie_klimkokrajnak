import pygame

from reaction import reaction_game
from number_memory import number_memory_game
from sequence import sequence_game
from typing_game import typing_game
from ui import draw_text


def menu(screen, title_font, button_font, small_font, score_font):
    clock = pygame.time.Clock()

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
    games = {
        "Rýchlosť reakcie": reaction_game,
        "Rýchlosť písania": typing_game,
        "Číselná pamäť": number_memory_game,
        "Sekvenčná pamäť": sequence_game,
    }

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for name, icon, rect in buttons:
                    if rect.collidepoint(event.pos):
                        selected = name
                        break

        if selected in games:
            game = games[selected]
            selected = None
            if game(screen, title_font, button_font, small_font, score_font) == "quit":
                return

        screen.fill((27, 38, 59))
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

        pygame.display.flip()
        clock.tick(60)
