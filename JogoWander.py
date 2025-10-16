import pygame
import math
from Static import Kinematic, KinematicSeek, KinematicArrive, KinematicWander

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()


character = Kinematic(position=[100.0, 100.0])
target = Kinematic(position=[100.0, 300.0])
wander = KinematicWander(character, max_speed=100, max_rotation=2.0)

running = True
while running:
    dt = clock.tick(60) / 1000  

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEMOTION:
            target.position[0], target.position[1] = event.pos

   
    steering = wander.get_steering()
    character.update(steering, dt)

    screen.fill((30, 30, 30))
    pygame.draw.circle(screen, (0, 255, 0), (int(character.position[0]), int(character.position[1])), 15)
    pygame.draw.circle(screen, (255, 0, 0), (int(target.position[0]), int(target.position[1])), 10)
    pygame.display.flip()

pygame.quit()