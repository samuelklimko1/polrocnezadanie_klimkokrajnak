import pygame


def main():
    pygame.init()
    screen = pygame.display.set_mode((640, 400))
    pygame.display.set_caption("Human benchmark - Klimko, Krajňák")
    clock = pygame.time.Clock()

    title_font = pygame.font.Font("Poppins-Bold.ttf", 40)
    button_font = pygame.font.Font("Poppins-Medium.ttf", 24)
    title = title_font.render("Human benchmark", True, "white")
    title_rect = title.get_rect(center=(320, 55))

    buttons = [
        ("Rýchlosť reakcie", pygame.Rect(50, 105, 260, 110)),
        ("Rýchlosť písania", pygame.Rect(330, 105, 260, 110)),
        ("Číselná pamäť", pygame.Rect(50, 235, 260, 110)),
        ("Sekvenčná pamäť", pygame.Rect(330, 235, 260, 110)),
    ]
    selected = None

    while True:
        for event in pygame.event.get():
            window_closed = event.type == pygame.QUIT
            escape_pressed = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            if window_closed or escape_pressed:
                pygame.quit()
                return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for name, rect in buttons:
                    if rect.collidepoint(event.pos):
                        selected = name

        screen.fill((27, 38, 59))
        screen.blit(title, title_rect)

        for name, rect in buttons:
            color = (55, 67, 87)

            # Hover efekt
            if rect.collidepoint(pygame.mouse.get_pos()):
                color = (80, 95, 120)

            if name == selected:
                color = (51, 97, 158)

            pygame.draw.rect(screen, color, rect, border_radius=6)

            label = button_font.render(name, True, "white")
            label_rect = label.get_rect(center=rect.center)
            screen.blit(label, label_rect)

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()