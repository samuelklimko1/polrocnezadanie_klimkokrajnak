import pygame

from menu import menu


def main():
    pygame.init()
    screen = pygame.display.set_mode((640, 500))
    pygame.display.set_caption("Human benchmark - Klimko, Krajňák")

    title_font = pygame.font.Font("Poppins-Bold.ttf", 40)
    button_font = pygame.font.Font("Poppins-Medium.ttf", 24)
    small_font = pygame.font.Font("Poppins-Medium.ttf", 17)
    score_font = pygame.font.Font("Poppins-Bold.ttf", 54)

    menu(screen, title_font, button_font, small_font, score_font)
    pygame.quit()


if __name__ == "__main__":
    main()
