import pygame
from pygame.math import Vector2
import random
from SteeringBehavioius import Separation  

class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0,0)

class Character:
    def __init__(self, position, color=(0, 0, 255)):
        self.position = Vector2(position)
        self.color = color
        self.velocity = Vector2()
        self.radius = 15
        self.max_speed = 2

    def move(self):
        if self.velocity.length() > self.max_speed:
            self.velocity.scale_to_length(self.max_speed)
        self.position += self.velocity

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), self.radius)

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Movimento de Separação")
clock = pygame.time.Clock()

player = Character(Vector2(400, 300), color=(0,0,255))
targets = [Character(Vector2(random.randint(50,750), random.randint(50,550)), color=(255,0,0))
           for _ in range(6)]

running = True
while running:
    dt = clock.tick(60) / 1000
    screen.fill((30, 30, 30))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    mouse_pos = Vector2(pygame.mouse.get_pos())
    player.velocity = (mouse_pos - player.position).normalize() * 2 if (mouse_pos - player.position).length() > 1 else Vector2(0,0)
    player.move()

    for target in targets:
        sep = Separation(target, [player] + [t for t in targets if t != target],
                         threshold=300, decay_coefficient=5.0, max_acceleration=5.0)
        steering = sep.get_steering()
        target.velocity += steering.linear
        target.move()

    player.draw(screen)
    for target in targets:
        target.draw(screen)

    pygame.display.flip()

pygame.quit()
