import pygame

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
