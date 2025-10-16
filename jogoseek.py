import pygame
from pygame.math import Vector2
from SteeringBehavioius import Seek

# ------------------------------
# Classe do personagem
# ------------------------------
class Character:
    def __init__(self, position):
        self.position = Vector2(position)
        self.velocity = Vector2(0,0)
        self.max_speed = 200

    def update(self, steering, dt):
        #Atualiza a velocidade com a aceleração linear
        self.velocity += steering.linear * dt

        #Limita a velocidade maxima
        if self.velocity.length() > self.max_speed:
            self.velocity = self.velocity.normalize() * self.max_speed
        
        #Atualiza a posição
        self.position += self.velocity * dt

# ------------------------------
# Inicialização do Pygame
# ------------------------------

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Seek Steering Behaviors")
clock = pygame.time.Clock()

#Criar personagem
agent = Character((100, 100))

# ------------------------------
# Loop principal do jogo
# ------------------------------
running = True
while running:
    dt = clock.tick(60) / 1000.0

    #Eventos
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    #Alvo = posição do mouse
    mouse_pos = Vector2(pygame.mouse.get_pos())

    #Criar comportamento Seek
    seek = Seek(agent, mouse_pos, max_acceleration= 300)
    steering = seek.get_steering()

    #Atualizar agente
    agent.update(steering, dt)


    # ------------------------------
    # Renderização
    # ------------------------------
    screen.fill((30, 30, 30))
    pygame.draw.circle(screen, (0, 255, 0), (int(agent.position.x), int(agent.position.y)), 15)
    pygame.draw.circle(screen, (255, 0, 0), (int(mouse_pos.x), int(mouse_pos.y)), 10)

    pygame.display.flip()

pygame.quit()
