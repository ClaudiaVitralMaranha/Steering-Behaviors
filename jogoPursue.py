import pygame
from pygame.math import Vector2
import sys
import math
from SteeringBehavioius import Seek2, Pursue

class Kinematic:
    def __init__(self, position=(0, 0), velocity=(0, 0)):
        self.position = Vector2(position)
        self.velocity = Vector2(velocity)

class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0, 0)
        self.angular = 0.0

class Agent:
    def __init__(self, position, color):
        self.position = Vector2(position)
        self.velocity = Vector2(0, 0)
        self.acceleration = Vector2(0, 0)
        self.color = color
        self.radius = 12
        self.max_speed = 180

    def update(self, dt):
        self.velocity += self.acceleration * dt
        if self.velocity.length() > self.max_speed:
            self.velocity.scale_to_length(self.max_speed)
        self.position += self.velocity * dt

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), self.radius)

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Comportamento Pursue")
clock = pygame.time.Clock()

target = Agent((400, 300), (0, 150, 255))   
pursuer = Agent((100, 100), (255, 80, 80))

pursue_behavior = Pursue(pursuer, target, max_acceleration=300, max_prediction=1.0)

running = True
show_prediction = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                show_prediction = not show_prediction
    
    #Controle com setas
    keys = pygame.key.get_pressed()
    move = Vector2(0, 0)
    if keys[pygame.K_UP]:
            move.y = -1
    if keys[pygame.K_DOWN]:
        move.y = 1
    if keys[pygame.K_LEFT]:
        move.x = -1
    if keys[pygame.K_RIGHT]:
        move.x = 1
    if move.length() > 0:
        move = move.normalize() * target.max_speed
    target.velocity = move

    #Comportamento Pursue
    steering = pursue_behavior.get_steering()
    pursuer.acceleration = steering.linear

    # atualizar física
    target.update(dt)
    pursuer.update(dt)
    
    #Calcular o ponto previsto
    direction = target.position - pursuer.position
    distance = direction.length()
    speed = pursuer.velocity.length()
    if speed <= distance / pursue_behavior.max_prediction:
        prediction = pursue_behavior.max_prediction
    else:
        prediction = distance/speed if speed >0 else pursue_behavior.max_prediction
    predicted_pos = target.position + target.velocity * prediction

    screen.fill((20, 20, 30))
    target.draw(screen)
    pursuer.draw(screen)

    #Desenha a linha entre o pursuer e o target
    pygame.draw.line(screen, (200, 200, 100), (int(pursuer.position.x), int(pursuer.position.y)), (int(target.position.x), int(target.position.y)), 1)

    if show_prediction:
        pygame.draw.circle(screen, (120, 255, 100), (int(predicted_pos.x), int(predicted_pos.y)), 6)
            
    pygame.display.flip()

pygame.quit()