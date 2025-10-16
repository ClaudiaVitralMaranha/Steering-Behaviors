import math
import random

class Vector2D:
    # Representa o vetor em duas direções
    def __init__(self, x=0.0, y=0.0):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vector2D(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other):
        return Vector2D(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):
        return Vector2D(self.x * scalar, self.y * scalar)
    
    def __truediv__(self, scalar):
        return Vector2D(self.x / scalar, self.y / scalar)

    def length(self):
        return math.sqrt(self.x**2 + self.y**2)
    
    def normalize(self):
        l = self.length()
        return Vector2D(self.x / l, self.y / l) if l != 0 else Vector2D()
    
    def __repr__(self):
        return f"Vector2D(x={self.x:.2f}, z={self.y:.2f})"
    
    def __iter__(self):
        yield self.x
        yield self.y

    def __getitem__(self, index):
        return self.x if index == 0 else self.y

    def __setitem__(self, index, value):
        if index == 0:
            self.x = value
        else:
            self.y = value
    
class Static:
    # Representa o estado estático de um personagem em 2D
    # Inclui posição (Vector2D) e orientação (angulo em radianos)
    def __init__(self, position=None, orientation=0.0):
        self.position = position if position else Vector2D()
        self.orientation = orientation
    
    def __repr__(self):
        return f"Static(position={self.position}, orientation={self.orientation:.2f})"
        
# Classe do movimento -> com posição, orientação, velocidade e rotação
class Kinematic:
    def __init__(self, position=(0.0,0.0), orientation=0.0, velocity=(0.0,0.0), rotation=0.0):
        self.position = list(position)
        self.orientation = orientation
        self.velocity = list(velocity)
        self.rotation = rotation

    #Atualiza a posição, velocidade e orientação de acordo com o tempo e acelerações passadas
    def update(self, steering, time):
        # Atualiza a posição
        self.position[0] += self.velocity[0] * time
        self.position[1] += self.velocity[1] * time

        # Atualiza a velocidade
        self.velocity[0] = steering.velocity[0]
        self.velocity[1] = steering.velocity[1]

        # Atualiza a orientação
        self.orientation += steering.rotation *time
        self.position[0] += steering.velocity[0] * time
        self.position[1] += steering.velocity[1] * time

        vx, vy = self.velocity
        speed = math.hypot(vx, vy)

    #Atualiza a orientação de acordo com a direção do vetor velocidade
    def get_new_orientation(self):
        vx, vz = self.velocity
        if vx != 0.0 or vz != 0.0:
            return math.atan2(-vx, vz)
        return self.orientation

#Valores de aceleração linear(velocity) e rotação (rotation)
class SteeringOutput:
    def __init__(self, velocity=(0.0,0.0), rotation=0.0):
        self.velocity = list(velocity)
        self.rotation = rotation

#Esse movimentos são cinemáticos ou seja, não consideram aceleração
#Aponta e move diretamente para o alvo
#tornar a velocidade do personagem igual ao vetor que aponta para o alvo com magnitude max_speed
class KinematicSeek:
    def __init__(self, character, target, max_speed):
        self.character = character
        self.target = target
        self.max_speed = max_speed

    def get_steering(self):
        steering = SteeringOutput()
        #Vetor direção
        dx = self.target.position[0] - self.character.position[0]
        dz = self.target.position[1] - self.character.position[1]
        #Distância
        length = math.hypot(dx, dz)
        #Vetor unitário
        if length > 0:
            dx /= length
            dz /= length

        #Velocidade desejada
        steering.velocity[0] = dx * self.max_speed
        steering.velocity[1] = dz * self.max_speed

        self.character.orientation = self.character.get_new_orientation()
        steering.rotation = 0
        return steering

#O inverso de seek -> aponta e move diretamente para longe do alvo
class KinematicFlee:
    def __init__(self, character, target, max_speed):
        self.character = character
        self.target = target
        self.max_speed = max_speed

    def get_steering(self):
        steering = SteeringOutput()

        # Direção oposta ao alvo
        dx = self.character.position[0] - self.target.position[0]
        dy = self.character.position[1] - self.target.position[1]

        length = math.hypot(dx, dy)
        if length > 0:
            dx /= length
            dy /= length
            steering.velocity[0] = dx * self.max_speed
            steering.velocity[1] = dy * self.max_speed
        else:
            #Quando distancia = 0 -> há uma singularidade -> deixar a velocidade zero
            steering.velocity = [0.0, 0.0]

        steering.rotation = 0
        return steering

#aproxima-se do alvo mas desacelera conforme se aproxima-> evita parar bruscamente ou ultrapassar
class KinematicArrive:
    def __init__(self, character, target, max_speed, radius = 10.0, time_to_target = 0.25 ):
        self.character = character
        self.target = target
        self.max_speed = max_speed
        self.radius = radius
        self.time_to_target = time_to_target

    def get_steering(self):
        steering = SteeringOutput()

       # Direção até o alvo
        dx = self.target.position[0] - self.character.position[0]
        dz = self.target.position[1] - self.character.position[1]
        distance = math.hypot(dx, dz)

        # Se estiver dentro do raio, não precisa se mover
        if distance < self.radius:
            return None

        # Queremos chegar ao alvo em time_to_target segundos
        dx /= self.time_to_target
        dz /= self.time_to_target

        # Limita à velocidade máxima
        speed = math.hypot(dx, dz)
        if speed > self.max_speed:
            dx = (dx / speed) * self.max_speed
            dz = (dz / speed) * self.max_speed

        #velocidade de saída
        steering.velocity[0] = dx
        steering.velocity[1] = dz

        self.character.orientation = self.character.get_new_orientation()
        steering.rotation = 0

        return steering

#Wander cinemático
class KinematicWander:
    def __init__(self, character, max_speed, max_rotation):
        self.character = character
        self.max_speed =max_speed
        self.max_rotation = max_rotation
    
    def get_steering(self):
        steering = SteeringOutput()

        self.character.orientation += self.random_binomial() * self.max_rotation
        #Temos a velocidade a partir da orientaçao atual, converte orientação em vetor unitario
        orientation = self.character.orientation
        steering.velocity[0] = math.sin(orientation) * self.max_speed
        steering.velocity[1] = math.cos(orientation) * self.max_speed

        return steering
    
    @staticmethod
    def random_binomial():
        #Gera um numero entre -1 e 1
        #Perturba ação a cada frame
        return random.random() - random.random()
        
class Seek:
    #guarda os dados cinematicos do personagem e do alvo
    def __init__(self, character, target, max_aceleration):
        self.character = character
        self.target = target
        self.max_aceleration = max_aceleration

    def get_steering(self):
        steering = SteeringOutput()

        dx = self.target.position[0] - self.character.position[0]
        dy = self.target.position[1] - self.character.position[1]

        lenght = math.hypot(dx, dy)
        if lenght>0:
            dx /= lenght
            dy /= lenght
        