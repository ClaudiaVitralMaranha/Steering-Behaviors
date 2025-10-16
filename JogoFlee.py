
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
        self.angular = 0

# ---------------------------
# Character
# ---------------------------
class Character:
    def __init__(self, x, y):
        self.position = Vector2(x, y)
        self.velocity = Vector2(0, 0)
        self.max_speed = 5
        self.color = (255, 0, 0)
        self.radius = 15

    def update(self, steering):
        #Atualiza a velocidade e a psoição
        self.velocity += steering.linear
        if self.velocity.length() > self.max_speed:
            self.velocity = self.velocity.normalize() * self.max_speed
        self.position += self.velocity
    
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), self.radius)


# ---------------------------
# Corpo do jogo
# ---------------------------
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Flee Steering Behaviors")
clock = pygame.time.Clock()

player = Character(400, 300)
enemy = Character(random.randint(0,800), random.randint(0,600))
enemy.color = (0, 0, 255)

#O inimigo vai fazer um flee do player
flee_behavior = Flee(enemy, player.position, max_acceleration = 0.04)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    mouse_pos = Vector2(pygame.mouse.get_pos())
    player.position = mouse_pos

    #Atualiza o ininmigo usando flee
    flee_behavior.target = player.position
    steering = flee_behavior.get_steering()
    enemy.update(steering)

    screen.fill((255, 255, 255))
    player.draw(screen)
    enemy.draw(screen)
    pygame.display.flip()

    clock.tick(60)

pygame.quit()
