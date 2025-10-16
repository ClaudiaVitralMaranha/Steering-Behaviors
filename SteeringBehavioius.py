
import math
import random
import pygame
from pygame.math import Vector2

# ---------------------------
# KINEMATIC / STEERING OUTPUT
# ---------------------------

class Kinematic:
    """Estado cinemático simples (posição, orientação, velocidade, rotação)."""
    def __init__(self, position=(0.0, 0.0), orientation=0.0, velocity=(0.0, 0.0), rotation=0.0):
        self.position = Vector2(position)
        self.orientation = orientation
        self.velocity = Vector2(velocity)
        self.rotation = rotation

    def update(self, steering, maxSpeed, time):
        """Atualiza posição, orientação, velocidade e rotação a partir de um SteeringOutput."""
        # posição e orientação
        self.position += self.velocity * time
        self.orientation += self.rotation * time

        # velocidade e rotação
        if steering is not None:
            self.velocity += steering.linear * time
            self.rotation += steering.angular * time

        # limitar velocidade
        if self.velocity.length() > maxSpeed:
            self.velocity.scale_to_length(maxSpeed)

    def get_new_orientation(self):
        if self.velocity.length_squared() > 0:
            return math.atan2(self.velocity.y, self.velocity.x)
        return self.orientation


class SteeringOutput:
    def __init__(self, linear=(0.0, 0.0), angular=0.0):
        self.linear = Vector2(linear)
        self.angular = angular


# ---------------------------
# HELPERS
# ---------------------------

def map_to_range(rotation):
    """Mapeia ângulo para (-pi, pi)."""
    while rotation > math.pi:
        rotation -= 2 * math.pi
    while rotation < -math.pi:
        rotation += 2 * math.pi
    return rotation

def random_binomial():
    return random.random() - random.random()


# ---------------------------
# BEHAVIORS
# ---------------------------

class Seek:
    def __init__(self, character, target, max_acceleration):
        self.character = character
        self.target = target
        self.max_acceleration = max_acceleration

    def get_steering(self):
        steering = SteeringOutput()
        steering.linear = self.target - self.character.position
        if steering.linear.length() > 0:
            steering.linear = steering.linear.normalize() * self.max_acceleration
        steering.angular = 0.0
        return steering

class Seek2:
    def __init__(self, character, target, max_acceleration):
        self.character = character
        self.target = target
        self.max_acceleration = max_acceleration

    def get_steering(self):
        steering = SteeringOutput()
        steering.linear = self.target.position - self.character.position
        if steering.linear.length() > 0:
            steering.linear = steering.linear.normalize() * self.max_acceleration
        steering.angular = 0.0
        return steering
    
class Flee(Seek):
    def get_steering(self):
        steering = super().get_steering()
        steering.linear *= -1
        return steering


class Target:
    def __init__(self, position=(0, 0)):
        self.position = Vector2(position)
        self.orientation = 0.0  # alguns comportamentos (Align/Face) requerem orientation


class Arrive:
    def __init__(self, character, target, max_acceleration, max_speed, target_radius, slow_radius, time_to_target=0.1):
        self.character = character
        self.target = target
        self.max_acceleration = max_acceleration
        self.max_speed = max_speed
        self.target_radius = target_radius
        self.slow_radius = slow_radius
        self.time_to_target = time_to_target

    def get_steering(self):
        steering = SteeringOutput()
        direction = self.target.position - self.character.position
        distance = direction.length()

        # já no alvo
        if distance < self.target_radius:
            return None

        # determina velocidade alvo
        if distance > self.slow_radius:
            target_speed = self.max_speed
        else:
            target_speed = self.max_speed * distance / self.slow_radius

        # calcula target velocity
        if distance > 0:
            target_velocity = direction.normalize() * target_speed
        else:
            target_velocity = Vector2(0, 0)

        # aceleração necessária
        steering.linear = (target_velocity - self.character.velocity) / self.time_to_target

        # limitar aceleração
        if steering.linear.length() > self.max_acceleration:
            steering.linear.scale_to_length(self.max_acceleration)

        steering.angular = 0.0
        return steering


class Align:
    def __init__(self, character, target, max_angular_acceleration, max_rotation, target_radius, slow_radius, time_to_target=0.1):
        self.character = character
        self.target = target  # espera-se que target tenha .orientation
        self.max_angular_acceleration = max_angular_acceleration
        self.max_rotation = max_rotation
        self.target_radius = target_radius
        self.slow_radius = slow_radius
        self.time_to_target = time_to_target

    def get_steering(self):
        steering = SteeringOutput()

        rotation = self.target.orientation - self.character.orientation
        rotation = map_to_range(rotation)
        rotation_size = abs(rotation)

        if rotation_size < self.target_radius:
            steering.angular = 0.0
            steering.linear = Vector2(0, 0)
            return steering

        # determina rotação alvo (magnitude)
        if rotation_size > self.slow_radius:
            target_rotation = self.max_rotation
        else:
            target_rotation = self.max_rotation * rotation_size / self.slow_radius

        # aplica sinal
        target_rotation *= rotation / rotation_size

        # aceleração angular necessária
        steering.angular = (target_rotation - self.character.rotation) / self.time_to_target

        # limitar aceleração angular
        if abs(steering.angular) > self.max_angular_acceleration:
            steering.angular = (steering.angular / abs(steering.angular)) * self.max_angular_acceleration

        steering.linear = Vector2(0, 0)
        return steering


class VelocityMatch:
    def __init__(self, character, target, max_acceleration, time_to_target=0.1):
        self.character = character
        self.target = target
        self.max_acceleration = max_acceleration
        self.time_to_target = time_to_target

    def get_steering(self):
        steering = SteeringOutput()
        steering.linear = (self.target.velocity - self.character.velocity) / self.time_to_target
        if steering.linear.length() > self.max_acceleration:
            steering.linear.scale_to_length(self.max_acceleration)
        steering.angular = 0.0
        return steering


class Pursue(Seek2):
    def __init__(self, character, target, max_acceleration=300, max_prediction=1.0):
        super().__init__(character, target, max_acceleration)
        self.max_prediction = max_prediction

    def get_steering(self):
        direction = self.target.position - self.character.position
        distance = direction.length()
        speed = self.character.velocity.length()

        if speed <= distance / self.max_prediction:
            prediction = self.max_prediction
        else:
            prediction = distance / speed if speed > 0 else self.max_prediction

        predicted_pos = self.target.position + self.target.velocity * prediction
        temp_target = Kinematic(position=predicted_pos, velocity=self.target.velocity)
        seek_behavior = Seek2(self.character, temp_target, self.max_acceleration)
        return seek_behavior.get_steering()


class Evade(Flee):
    def __init__(self, character, target, max_acceleration=200, max_prediction=1.0):
        super().__init__(character, target, max_acceleration)
        self.max_prediction = max_prediction

    def get_steering(self):
        direction = self.target.position - self.character.position
        distance = direction.length()
        speed = self.character.velocity.length()

        if speed <= distance / self.max_prediction:
            prediction = self.max_prediction
        else:
            prediction = distance / speed if speed > 0 else self.max_prediction

        predicted_pos = self.target.position + self.target.velocity * prediction
        temp_target = Kinematic(position=predicted_pos, velocity=self.target.velocity)
        flee_behavior = Flee(self.character, temp_target, self.max_acceleration)
        return flee_behavior.get_steering()


class Face(Align):
    """Gira o character para olhar para o target (posição)."""
    def __init__(self, character, target, max_angular_acceleration, max_rotation, target_radius, slow_radius, time_to_target=0.1):
        # armazenamos os parâmetros mas não forçamos target ser de tipo específico
        super().__init__(character, target, max_angular_acceleration, max_rotation, target_radius, slow_radius, time_to_target)

    def get_steering(self):
        # calcula direção do target (posição)
        direction = self.target.position - self.character.position
        # se estiver no mesmo ponto, nada a fazer
        if direction.length_squared() == 0:
            steering = SteeringOutput()
            steering.angular = 0.0
            steering.linear = Vector2(0, 0)
            return steering

        # cria target explícito com orientation desejada
        explicit_target = type('TempTarget', (), {})()
        explicit_target.orientation = math.atan2(direction.y, direction.x)
        # usa Align (super) em cima do explicit_target
        old_target = self.target
        self.target = explicit_target
        steering = super().get_steering()
        self.target = old_target
        return steering


class LookWhereYoureGoing:
    """Gira o character na direção de sua velocidade (se estiver se movendo)."""
    def __init__(self, character, max_angular_acceleration, max_rotation, target_radius, slow_radius, time_to_target=0.1):
        self.character = character
        # parâmetros que serão usados para criar um Align temporário
        self.max_angular_acceleration = max_angular_acceleration
        self.max_rotation = max_rotation
        self.target_radius = target_radius
        self.slow_radius = slow_radius
        self.time_to_target = time_to_target

    def get_steering(self):
        if self.character.velocity.length_squared() == 0:
            return None

        explicit_target = type('TempTarget', (), {})()
        explicit_target.orientation = math.atan2(self.character.velocity.y, self.character.velocity.x)

        align_behavior = Align(self.character, explicit_target,
                               self.max_angular_acceleration, self.max_rotation,
                               self.target_radius, self.slow_radius, self.time_to_target)
        return align_behavior.get_steering()


class Wander:
    """Wander baseado em Face + círculo projetado à frente."""
    def __init__(self, character, wander_offset=50.0, wander_radius=30.0, wander_rate=0.5,
                 max_acceleration=100.0, max_angular_acceleration=5.0, max_rotation=math.pi,
                 target_radius=0.05, slow_radius=0.3, time_to_target=0.1):
        self.character = character
        self.wander_offset = wander_offset
        self.wander_radius = wander_radius
        self.wander_rate = wander_rate
        self.wander_orientation = 0.0
        self.max_acceleration = max_acceleration
        self.max_angular_acceleration = max_angular_acceleration
        self.max_rotation = max_rotation
        self.target_radius = target_radius
        self.slow_radius = slow_radius
        self.time_to_target = time_to_target

    def get_steering(self):
        # Gera variação aleatória na orientação
        self.wander_orientation += random_binomial() * self.wander_rate

        # Calcula orientação alvo
        target_orientation = self.wander_orientation + self.character.orientation

        # Calcula o centro do círculo wander à frente do personagem
        circle_center = Vector2(math.cos(self.character.orientation),
                                math.sin(self.character.orientation)) * self.wander_offset
        circle_center = self.character.position + circle_center

        # Calcula o ponto na borda do círculo
        target_position = circle_center + Vector2(math.cos(target_orientation),
                                                  math.sin(target_orientation)) * self.wander_radius

        # Cria alvo temporário
        explicit_target = type('TempTarget', (), {})()
        explicit_target.position = Vector2(target_position)

        # Usa Face para orientar-se ao ponto
        face_behavior = Face(self.character, explicit_target,
                             self.max_angular_acceleration, self.max_rotation,
                             self.target_radius, self.slow_radius, self.time_to_target)
        steering = face_behavior.get_steering()

        # Aplica aceleração linear na direção atual
        linear = Vector2(math.cos(self.character.orientation),
                         math.sin(self.character.orientation)) * self.max_acceleration
        if steering is None:
            steering = SteeringOutput()
        steering.linear = linear
        return steering


# ---------------------------
# PATH FOLLOWING
# ---------------------------

class Path:
    """Caminho discreto representado por uma lista de Vector2."""
    def __init__(self, points):
        self.points = [Vector2(p) for p in points]

    def get_param(self, position):
        """Retorna o índice (param) do ponto mais próximo ao vetor 'position'."""
        closest_param = 0
        min_dist = float('inf')
        for i, point in enumerate(self.points):
            dist = (position - point).length()
            if dist < min_dist:
                min_dist = dist
                closest_param = i
        return closest_param

    def get_position(self, param):
        param = int(param) % len(self.points)
        return self.points[param]


class FollowPath:
    def __init__(self, character, path, path_offset=1, max_acceleration=200, predict_time=0.1):
        # cria um target temporário com a posição inicial do caminho
        self.character = character
        self.path = path
        self.path_offset = path_offset
        self.max_acceleration = max_acceleration
        self.predict_time = predict_time
        # target temporário
        self.target = Target(self.path.get_position(0))

    def get_steering(self):
        future_pos = self.character.position + self.character.velocity * self.predict_time
        current_param = self.path.get_param(future_pos)
        target_param = current_param + self.path_offset
        self.target.position = self.path.get_position(target_param)

        seek_behavior = Seek2(self.character, self.target, self.max_acceleration)
        return seek_behavior.get_steering()


# ---------------------------
# AGENT (DRAW / UPDATE)
# ---------------------------

class Agent:
    def __init__(self, position, color=(255, 0, 0), radius=8, max_speed=150):
        self.position = Vector2(position)
        self.velocity = Vector2(0, 0)
        self.acceleration = Vector2(0, 0)
        self.orientation = 0.0
        self.rotation = 0.0
        self.color = color
        self.radius = radius
        self.max_speed = max_speed

    def update(self, steering, dt):
        """Atualiza física integrando steering (SteeringOutput)."""
        if steering is not None:
            # aplicar aceleração (steering.linear) e aceleração angular (steering.angular)
            self.acceleration = Vector2(steering.linear)
            self.rotation += steering.angular * dt
        else:
            self.acceleration = Vector2(0, 0)

        # atualiza velocidade e limita
        self.velocity += self.acceleration * dt
        if self.velocity.length() > self.max_speed:
            self.velocity.scale_to_length(self.max_speed)

        # atualiza posição e orientação
        self.position += self.velocity * dt
        # atualiza orientação de forma conveniente (pode-se usar get_new_orientation)
        if self.velocity.length_squared() > 0:
            self.orientation = math.atan2(self.velocity.y, self.velocity.x)

    def draw(self, screen):
        # desenha um círculo representando o agente
        pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), self.radius)


# ---------------------------
# GROUP / AVOIDANCE BEHAVIORS
# ---------------------------

class Separation:
    def __init__(self, character, targets, threshold, decay_coefficient, max_acceleration):
        self.character = character
        self.targets = targets
        self.threshold = threshold
        self.decay_coefficient = decay_coefficient
        self.max_acceleration = max_acceleration

    def get_steering(self):
        steering = SteeringOutput()
        steering.linear = Vector2(0, 0)

        for target in self.targets:
            if target is self.character:
                continue
            direction = self.character.position - target.position
            distance = direction.length()
            if distance <= 0:
                continue
            if distance >= self.threshold:
                continue

            # força decai com o quadrado da distância (ou outra fórmula escolhida)
            strength = min(self.decay_coefficient / (distance * distance), self.max_acceleration)
            steering.linear += direction.normalize() * strength

        if steering.linear.length() > self.max_acceleration:
            steering.linear.scale_to_length(self.max_acceleration)

        steering.angular = 0.0
        return steering


class CollisionAvoidance:
    def __init__(self, character, targets, max_acceleration):
        self.character = character
        self.targets = targets
        self.max_acceleration = max_acceleration

    def get_steering(self):
        shortest_time = float('inf')
        first_target = None
        first_min_separation = 0.0
        first_distance = 0.0
        first_relative_pos = Vector2(0, 0)
        first_relative_vel = Vector2(0, 0)

        for target in self.targets:
            if target is self.character:
                continue
            relative_pos = target.position - self.character.position
            relative_vel = target.velocity - self.character.velocity
            relative_speed = relative_vel.length()

            if relative_speed == 0:
                continue

            time_to_collision = -relative_pos.dot(relative_vel) / (relative_speed ** 2)
            distance = relative_pos.length()
            min_separation = distance - relative_speed * time_to_collision

            if min_separation > (self.character.radius + target.radius) * 2:
                continue

            if 0 < time_to_collision < shortest_time:
                shortest_time = time_to_collision
                first_target = target
                first_min_separation = min_separation
                first_distance = distance
                first_relative_pos = relative_pos
                first_relative_vel = relative_vel

        if first_target is None:
            return None

        if first_min_separation <= 0 or first_distance < (self.character.radius + first_target.radius) * 2:
            relative_pos = first_target.position - self.character.position
        else:
            relative_pos = first_relative_pos + first_relative_vel * shortest_time

        if relative_pos.length() > 0:
            desired_direction = -relative_pos.normalize()
        else:
            desired_direction = Vector2(0, 0)

        steering = SteeringOutput()
        steering.linear = desired_direction * self.max_acceleration
        steering.angular = 0.0
        return steering


# ---------------------------
# OBSTACLE AVOIDANCE / COLLISION DETECTOR
# ---------------------------

class SimpleCollision:
    """Estrutura simples para retornar ponto de colisão e normal."""
    def __init__(self, position, normal):
        self.position = Vector2(position)
        self.normal = Vector2(normal)


class CollisionDetector:
    """Detector simples: exemplo para paredes retangulares ou limites.
       Aqui deixamos um método de exemplo que detecta colisão com um limite x = 10
       (você deve substituir por um detector baseado em mapa/shape real).
    """
    def get_collision(self, position, move_amount):
        # posição e move_amount: Vector2
        # Exemplo trivial: se o raio passar da linha x = 10
        future = position + move_amount
        if future.x > 10:
            collision_point = Vector2(10, position.y)
            normal = Vector2(-1, 0)
            return SimpleCollision(collision_point, normal)
        return None


class ObstacleAvoidance:
    def __init__(self, character, target, max_acceleration, collision_detector, avoid_distance, lookahead, orientation):
        self.character = character
        self.target = target
        self.max_acceleration = max_acceleration
        self.collision_detector = collision_detector
        self.avoid_distance = avoid_distance
        self.lookahead = lookahead
        self.orientation = orientation

    def get_steering(self):
        # raio de colisão a partir da velocidade atual
        if self.character.velocity.length() == 0:
            ray_vector = Vector2(math.cos(self.character.orientation), math.sin(self.character.orientation)) * self.lookahead
        else:
            ray_vector = self.character.velocity.normalize() * self.lookahead

        collision = self.collision_detector.get_collision(self.character.position, ray_vector)

        if not collision:
            return None

        target_position = collision.position + collision.normal * self.avoid_distance
        # cria target temporário
        temp_target = Target(target_position)
        seek_behavior = Seek(self.character, temp_target, self.max_acceleration)
        return seek_behavior.get_steering()


class Dummy:
    def __init__(self, position):
        self.position = Vector2(position)
        self.velocity = Vector2(0, 0)