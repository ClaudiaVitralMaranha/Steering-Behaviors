import pygame
from pygame.math import Vector2
import random
from SteeringBehavioius import Seek, Flee
# ---------------------------
# Steering Output
# ---------------------------
class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0, 0)


# ---------------------------
# Classe do Character
# ---------------------------
class Character:
    def __init__(self, x, y, color):
        self.position = Vector2(x, y)
        self.velocity = Vector2(0, 0)
        self.max_speed = 5
        self.color = color
        self.radius = 15

    def update(self, steering):
        self.velocity += steering.linear
        if self.velocity.length() > self.max_speed:
            self.velocity = self.velocity.normalize() * self.max_speed
        self.position += self.velocity

        #limitar o jogo ao tamanho da tela
        self.position.x = max(self.radius, min(800 - self.radius, self.position.x))
        self.position.y = max(self.radius, min(600 - self.radius, self.position.y))

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), self.radius)

# ---------------------------
# Base do jogo
# ---------------------------
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Movimento muda Seek e Flee")
clock = pygame.time.Clock()

player = Character(400, 300, (0, 255, 0))
enemy1 = Character(100, 100, (0, 0, 255))
enemy2 = Character(500,500,(255, 0, 0))

#Primieramente enemy1 persegue e enemy2 foge
behavior1 = Seek(enemy1, player.position, max_acceleration= 0.5)
behavior2 = Flee(enemy2, player.position, max_acceleration=0.5)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                behavior1, behavior2 = behavior2, behavior1

    mousepos = Vector2(pygame.mouse.get_pos())
    player.position = mousepos

    behavior1.target = player.position
    behavior2.target = player.position
    enemy1.update(behavior1.get_steering())
    enemy2.update(behavior2.get_steering())

    screen.fill((255, 255, 255))
    player.draw(screen)
    enemy1.draw(screen)
    enemy2.draw(screen)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()