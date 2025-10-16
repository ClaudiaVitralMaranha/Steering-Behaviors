import pygame
import math
from pygame.math import Vector2
from SteeringBehavioius import VelocityMatch

class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0, 0)
        self.angular = 0.0

class Kinematic:
    def __init__(self, position, velocity=None):
        self.position = Vector2(position)
        self.velocity = Vector2(0, 0) if velocity is None else Vector2(velocity)

# =====================================
# Codigo do Jogo
# =====================================
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Velocity Match")
clock = pygame.time.Clock()

character = Kinematic([WIDTH // 2, HEIGHT // 2])
target = Kinematic([WIDTH // 2, HEIGHT // 2])

vel_match = VelocityMatch(character, target, max_acceleration=200.0, time_to_target=0.5)

running = True
prev_mouse = Vector2(pygame.mouse.get_pos())
#guarda a posição do mouse no quadro anterior
while running:
    dt = clock.tick(60)/1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    #Movimento do target
    mouse_pos = Vector2(pygame.mouse.get_pos())

    target.velocity = (mouse_pos - prev_mouse) / dt
    target.position = mouse_pos
    prev_mouse = mouse_pos
    
    steering = vel_match.get_steering()
    if steering:
        character.velocity += steering.linear * dt
        character.position += character.velocity * dt

        character.position.x %= WIDTH
        character.position.y %= HEIGHT

    screen.fill((25, 25, 40))
    pygame.draw.circle(screen,(255, 50, 50),(int(target.position.x), int(target.position.y)), 10)
    pygame.draw.circle(screen,(70, 150, 50),(int(character.position.x), int(character.position.y)), 10)

    #desenhar a setinha
    
    if character.velocity.length() >1e-2:
        direction = character.velocity.normalize()
        tip = character.position + direction *20
        left = character.position + direction.rotate(150) * 8
        right = character.position + direction.rotate(-150) * 8
        pygame.draw.polygon(screen, (255, 255, 0), [tip, left, right])

    pygame.display.flip()

pygame.quit()

