import pygame
import math
from SteeringBehavioius import SteeringOutput, Kinematic, Align

def mapToRange(rotation):
    #Garante que o ângulo fique no intervalo (-pi, pi) -> "normaliza o angulo"
    while rotation > math.pi:
        rotation -= 2 * math.pi
    while rotation < -math.pi:
        rotation += 2 * math.pi
    return rotation


pygame.init()
WIDTH, HEIGHT = 800, 600
screen =pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Movimento alinhar")
clock = pygame.time.Clock()

#Criação dos agentes
character = Kinematic(orientation=0.0)
target = Kinematic(orientation=0.0)

#Comportamento align -> giro suave
align = Align(character= character, target = target, max_angular_acceleration=10.0, max_rotation=6.0, target_radius=0.02,
              slow_radius = 1.0, time_to_target=0.1)

#Ponto frontal -> aponta na direção do agente
#Pontos da base(esquerda e direita)
#Desenha o agente como um triangulo apontnado na direção da orientação
def draw_agent(x, y, orientation, color):
    size = 30
    points = [
        (x + math.cos(orientation) * size, y + math.sin(orientation) * size),
        (x + math.cos(orientation + 2.5) * size / 2, y + math.sin(orientation + 2.5) * size / 2),
        (x + math.cos(orientation - 2.5) * size / 2, y + math.sin(orientation - 2.5) * size / 2)
    ]
    pygame.draw.polygon(screen, color, points)

x, y = WIDTH//2, HEIGHT//2

running= True
while running:
    dt = clock.tick(60)/1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running =  False

    #atualiza a orientação do alvo
    mx, my = pygame.mouse.get_pos()  #obtem a posição do mouse
    dx, dy = mx - x, my - y          #calcula o vetor do agente até o mouse

    target.orientation = math.atan2(dy, dx)   #converte o vetor em angulo

    steering = align.get_steering()
    
    #Atualiza a rotação e orientação
    character.rotation += steering.angular * dt
    character.orientation += character.rotation * dt
    character.orientation %= 2 * math.pi

    screen.fill((255, 255, 255))
    draw_agent(x, y, character.orientation, (200, 80, 90))

    pygame.draw.circle(screen, (100, 149, 237), (mx, my), 6)

    pygame.display.flip() 
    
pygame.quit()

