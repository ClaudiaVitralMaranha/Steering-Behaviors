import pygame
import math
from pygame.math import Vector2
from SteeringBehavioius import Arrive

class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0,0)
        self.angular = 0.0

class Kinematic:
    def __init__(self, position, velocity = None):
        self.position = Vector2(position)
        self.velocity = Vector2(0,0) if velocity is None else Vector2(velocity)

# ===============================
# Corpo do jogo no Pygame
# ===============================     
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arrive dinamico")
clock = pygame.time.Clock()

character = Kinematic([WIDTH//2, HEIGHT//2])
target = Kinematic([WIDTH //2, HEIGHT//2])

arrive = Arrive(character=character, target=target, max_acceleration=400.0, max_speed=700.0, target_radius= 20.0, slow_radius= 160.0, time_to_target=0.3)

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            pygame.quit()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            target.position = Vector2(mx, my)
        
    steering= arrive.get_steering()
    if steering:
        character.velocity += steering.linear *dt

        if character.velocity.length() > arrive.max_speed:
            character.velocity.scale_to_length(arrive.max_speed)
        else:
            character.velocity *= 1.0

        character.position += character.velocity * dt

    screen.fill((20, 20, 40))

    pygame.draw.circle(screen, (255, 255, 255), (int(target.position.x), int(target.position.y)), int(arrive.slow_radius), 1)
    pygame.draw.circle(screen, (100, 255, 100), (int(target.position.x), int(target.position.y)), int(arrive.target_radius), 1)

    pygame.draw.circle(screen, (255, 50, 50), (int(target.position.x), int(target.position.y)), 8)
    pygame.draw.circle(screen, (100, 150, 255), (int(character.position.x), int(character.position.y)), 10)

    if character.velocity.length() > 1e-2:
        direction= character.velocity.normalize()
        tip = character.position + direction * 20 #Ponto daponta
        left = character.position + direction.rotate(150) * 8
        right = character.position + direction.rotate(-150) * 8   # sao os dois vertices da base
        pygame.draw.polygon(screen, (255, 255, 0), [tip, left,right])

    pygame.display.flip()

pygame.quit()