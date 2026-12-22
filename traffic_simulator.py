
import pygame
import sys

pygame.init()

# Window settings
WIDTH = 900
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SmartFlow AI - Traffic Simulation")

clock = pygame.time.Clock()

# Colours
GREY = (70, 70, 70)
WHITE = (255, 255, 255)
RED = (220, 40, 40)
GREEN = (30, 190, 70)
BLACK = (0, 0, 0)

# Initial traffic signal state
north_south_green = True

running = True

while running:

    # Handle user input
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Press SPACE to switch signal
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                north_south_green = not north_south_green

    # Background
    screen.fill((40, 130, 65))

    # Draw horizontal road
    pygame.draw.rect(
        screen, GREY, (0, 220, WIDTH, 160)
    )

    # Draw vertical road
    pygame.draw.rect(
        screen, GREY, (370, 0, 160, HEIGHT)
    )

    # Horizontal road markings
    for x in range(0, WIDTH, 60):
        pygame.draw.rect(
            screen, WHITE, (x, 296, 30, 5)
        )

    # Vertical road markings
    for y in range(0, HEIGHT, 60):
        pygame.draw.rect(
            screen, WHITE, (447, y, 5, 30)
        )

    # Traffic light colours
    ns_colour = GREEN if north_south_green else RED
    ew_colour = RED if north_south_green else GREEN

    # Draw traffic lights
    pygame.draw.circle(screen, ns_colour, (340, 210), 18)
    pygame.draw.circle(screen, ew_colour, (560, 390), 18)

    # Text
    font = pygame.font.SysFont("Arial", 25)

    message = (
        "North-South GREEN"
        if north_south_green
        else "East-West GREEN"
    )

    label = font.render(message, True, WHITE)
    screen.blit(label, (20, 20))

    help_text = font.render(
        "Press SPACE to change signal", True, WHITE
    )
    screen.blit(help_text, (20, 55))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
