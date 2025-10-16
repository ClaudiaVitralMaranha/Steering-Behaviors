import pygame
from pygame.math import Vector2
import math, random
from SteeringBehavioius import Align, Face, Wander, map_to_range

class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0,0)
        self.angular = 0.0

class Character:
    def __init__(self, position):
        self.position = Vector2(position)
        self.velocity = Vector2(0, 0)
        self.orientation = random.uniform(0, 2 * math.pi)
        self.rotation = 0.0
        self.max_speed = 150
        self.color = (0, 200, 255)
        self.radius = 15

    def update(self, steering, dt):
        # Atualiza velocidade e rotação
        self.velocity += steering.linear * dt
        if self.velocity.length() > self.max_speed:
            self.velocity.scale_to_length(self.max_speed)

        self.rotation += steering.angular * dt
        self.orientation += self.rotation * dt

        # Atualiza posição
        self.position += self.velocity * dt

        # Wrap-around
        self.position.x %= 800
        self.position.y %= 600

    def draw(self, screen):
        heading = Vector2(math.cos(self.orientation), math.sin(self.orientation))
        perp = Vector2(-heading.y, heading.x)
        p1 = self.position + heading * self.radius
        p2 = self.position - heading * self.radius * 0.5 + perp * self.radius * 0.5
        p3 = self.position - heading * self.radius * 0.5 - perp * self.radius * 0.5
        pygame.draw.polygon(screen, self.color, [p1, p2, p3])


pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Wander Dinâmico")
clock = pygame.time.Clock()

agent = Character(Vector2(400, 300))
wander = Wander(agent)

running = True
while running:
    dt = clock.tick(60) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    steering = wander.get_steering()
    agent.update(steering, dt)

    screen.fill((30, 30, 30))
    agent.draw(screen)
    pygame.display.flip()

pygame.quit()
