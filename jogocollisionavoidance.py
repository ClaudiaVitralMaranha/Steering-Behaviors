import pygame
import random
import math
from pygame.math import Vector2
from SteeringBehavioius import CollisionAvoidance

class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0, 0)

class Character:
    def __init__(self, position, color=(255, 0, 0)):
        self.position = Vector2(position)
        self.velocity = Vector2(random.uniform(-50, 50), random.uniform(-50, 50))
        self.color = color
        self.radius = 12
        self.max_speed = 200  
        self.max_acceleration = 200 

    def update(self, steering, dt):
        # Atualiza velocidade e posição
        if steering:
            self.velocity += steering.linear * dt

        # Limita velocidade
        if self.velocity.length() > self.max_speed:
            self.velocity.scale_to_length(self.max_speed)

        self.position += self.velocity * dt


        if self.position.x < self.radius or self.position.x > 800 - self.radius:
            self.velocity.x *= -1
        if self.position.y < self.radius or self.position.y > 600 - self.radius:
            self.velocity.y *= -1

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), self.radius)

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Collision Avoidance entre agentes")
clock = pygame.time.Clock()


# Cria várias bolinhas vermelhas
agents = [Character(Vector2(random.randint(50, 750), random.randint(50, 550))) for _ in range(30)]

running = True
while running:
    dt = clock.tick(60) / 1000.0  # Delta time em segundos

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False


    # Atualiza agentes com collision avoidance
    for a in agents:
        other_agents = [t for t in agents if t != a]
        behavior = CollisionAvoidance(a, other_agents, a.max_acceleration)
        steering = behavior.get_steering()
        a.update(steering, dt)

    # Desenho
    screen.fill((25, 25, 25))

    for a in agents:
        a.draw(screen)

    pygame.display.flip()

pygame.quit()

