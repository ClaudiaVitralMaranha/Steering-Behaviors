import pygame
import math
from pygame.math import Vector2
from SteeringBehavioius import Seek, Separation, Agent
from CombiningBehaviors import Steering, BehaviorAndWeight, BlendedSteering

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock =pygame.time.Clock()

agents = [Agent((WIDTH//2, HEIGHT//2), (255, 255, 0)),
         Agent((WIDTH//4, HEIGHT//4), (255, 255, 0)),
         Agent((3*WIDTH//4, HEIGHT//2), (255, 255, 0))]
other_agents = [Agent((WIDTH//8, HEIGHT//8), (255, 182, 193)),
         Agent((WIDTH//4, HEIGHT//3), (255, 182, 193)),
         Agent((3*WIDTH//4, HEIGHT//5), (255, 182, 193))]

all_agents = agents + other_agents

running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    mouse_pos = Vector2(pygame.mouse.get_pos())

    screen.fill((0,0,0))

    for agent in all_agents:
        seek = Seek(agent, mouse_pos, max_acceleration=100)
        
    
        separation = Separation(agent, other_agents, threshold=500, decay_coefficient=0.01, max_acceleration=0.3)

        blended = BlendedSteering(max_acceleration=500, max_rotation=0.2)
        blended.add_behavior(seek, weigth=0.4)
        blended.add_behavior(separation, weigth=0.6)

        steering = blended.get_steering()
        agent.update(steering, dt)
        agent.draw(screen)
        
    
    pygame.display.flip()
pygame.quit()
