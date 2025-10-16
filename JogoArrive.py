import pygame
import math
from Static import Kinematic, KinematicSeek, KinematicArrive

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

#Criação dos objetos
character = Kinematic(position=[100.0, 100.0])
target = Kinematic(position=[400.0, 300.0])
arrive = KinematicArrive(character, target, max_speed=100)
#Loop principal do jogo
running = True
while running:
    dt = clock.tick(60) / 1000  
    #Controle de eventos
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEMOTION:
            target.position[0], target.position[1] = event.pos

    #atualização do movimento
    steering = arrive.get_steering()
    character.update(steering, dt)
    #desenho
    screen.fill((30, 30, 30))
    pygame.draw.circle(screen, (0, 255, 0), (int(character.position[0]), int(character.position[1])), 15)
    pygame.draw.circle(screen, (255, 0, 0), (int(target.position[0]), int(target.position[1])), 10)
    pygame.display.flip()

pygame.quit()