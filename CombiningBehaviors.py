from pygame.math import Vector2
import math
class Steering:
    #armazena aceleração linear e angular
    def __init__(self, linear = None, angular = 0.0):
        self.linear = linear if linear is not None else Vector2(0,0)
        self.angular = angular

    def __add__(self, other):
        return Steering(self.linear + other.linear, self.angular + other.angular)

    def __mul__(self, scalar):
        return Steering(self.linear * scalar, self.angular * scalar)      
    
    def __rmul__(self, scalar):
        return self.__mul__(scalar)

class BehaviorAndWeight:
    def __init__(self, behavior, weigth):
        self.behavior = behavior
        self.weigth = weigth

class BlendedSteering:
    def __init__(self, max_acceleration, max_rotation):
        #Mantem uma lista de instancias de BehaviorAndWeight
        self.behaviors = []
        #Armazena aceleração e rotação maxima
        self.max_acceleration = float(max_acceleration)
        self.max_rotation = float(max_rotation)

    #Adiciona comportamento com peso
    def add_behavior(self, behavior, weigth):
        self.behaviors.append(BehaviorAndWeight(behavior, weigth))

    def get_steering(self):

        steering = Steering()

        for behavior in self.behaviors:
            steering_output = behavior.behavior.get_steering()
            # Converter SteeringOutput para Steering
            steering += Steering(steering_output.linear, steering_output.angular) * behavior.weigth

        
        
        # CORREÇÃO: Limitar rotação angular
        steering.angular = max(min(steering.angular, self.max_rotation), -self.max_rotation)

        return steering

def vector_length(v):
        return math.sqrt(v[0]**2 + v[1]**2)

class PrioritySteering:
    def __init__(self, groups, epsilon=0.0001):
        #Armazena uma lista de instancias de BlendedSteering, que possui conjuntos de comportamentos
        #com respectivos pesos
        if not hasattr(groups, '__iter__'):
            self.groups = [groups]
        else:
            self.groups = groups
        #Armazena o parametro epsilon(valor pequeno)
        self.epsilon = epsilon
    
    #retorna a celeração necessária
    def get_steering(self):

        steering = None

        for group in self.groups:
            #Cria uma estrutura de direção para acumular o resultado
            steering = group.get_steering()

            if vector_length(steering.linear) > self.epsilon or abs(steering.angular) > self.epsilon:
                return steering

        #Se chegou ate aqui entao nenhum grupo teve uma aceleraçao suficientemente grande
        #entao retorna a pequena aceleração do ultimo grupo
        return steering

#Representa um objetivo de movimento para um personagem. Cada atributo pode estar ativo ao nao
class Goal:
    def __init__(self, position=None, orientation=None, velocity=None, rotation=None):
        #flags que indicam se o canal esta ativo
        self.hasPosition = position is not None
        self.hasOrientation = orientation is not None
        self.hasVelocity = velocity is not None
        self.hasRotation = rotation is not None

        #Valores reais do objetivo
        self.position = position
        self.orientation = orientation
        self.velocity = velocity
        self.rotation = rotation

    #Atualiza os canais do goal, copiando apenas os que estao ativos
    def update_channels(self, other):
        if other.hasPosition:
            self.position = other.position
            self.hasPosition = True
        if other.hasOrientation:
            self.orientation = other.orientation
            self.hasOrientation = True
        if other.hasVelocity:
            self.velocity = other.velocity
            self.hasVelocity = True
        if other.hasRotation:
            self.rotation = other.rotation
            self.hasRotation = True
#Implementa o pipeline de steering, que combina multiplos targerters, decomposers e constraints para gerar o movimento
class SteeringPipeline:
    def __init__(self, targeters, decomposers, constraints, actuator, deadlock, constraint_steps, kinematic):
        self.targeters = targeters  #Lista de targeters (define metas)
        self.decomposers = decomposers  #Lista de decompositores (divide em submetas)
        self.constraints = constraints  #Lista de constraints (restrições, como obstáculos)
        self.actuator = actuator        #Atuador que transforma o objetivo em movimento
        self.deadlock = deadlock        #Estratégia alternativa caso nao se consiga caminho válido
        self.constraint_steps = constraint_steps  #Quantas vezes tentar resolver restrições
        self.kinematic = kinematic          #Estado cinemático atual(posicao, velocidade)

    #Retorna o steering final (aceleracao, velocidade ou comando de movimento)
    def get_steering(self):
        # Obter o objetivo principal a partir dos targeters
        goal = Goal()
        for targeter in self.targeters:
            target_goal = targeter.get_goal(self.kinematic)
            goal.update_channels(target_goal)

        # Decompor o objetivo em subobjetivos se necessário
        for decomposer in self.decomposers:
            goal = decomposer.decompose(self.kinematic, goal)

        # Loop de tentativa de encontrar caminho válido
        valid_path = False
        path = None

        for _ in range(self.constraint_steps):
            # Obter o caminho do atuador
            path = self.actuator.get_path(self.kinematic, goal)

            # Verificar todas as constraints
            violated = False
            for constraint in self.constraints:
                if constraint.willViolate(path): #se violar alguma restrição
                    goal = constraint.suggest(path, self.kinematic, goal)
                    violated = True
                    break  # reinicia loop para novo sub-goal

            if not violated:
                valid_path = True
                break
        #Se encontrou caminho valido, retorna o comando do atuador
        if valid_path:
            return self.actuator.output(path, self.kinematic, goal)

        # Se não achou caminho válido, usa deadlock
        return self.deadlock.get_steering()

class Targeter:
    def get_goal(self, kinematic):
        raise NotImplementedError
    

class ChaseTargeter(Targeter):
    def __init__(self, chased_character, lookahead=1.0):
        self.chasedCharacter = chased_character
        self.lookahead = lookahead

    def get_goal(self, kinematic):
        goal = Goal()
        #Posicao futura do personagem a ser perseguido
        goal.position = self.chasedCharacter.position + self.chasedCharacter.velocity * self.lookahead
        goal.hasPosition = True
        return goal

class Decomposer:
    def decompose(self, kinematic, goal):
        raise NotImplementedError

#Decomposer usa planejamento de caminho
class PlanningDecomposer(Decomposer):
    def __init__(self, graph, heuristic):
        self.graph = graph
        self.heuristic = heuristic

    def decompose(self, kinematic, goal):
        startNode = self.graph.getNode(kinematic.position)
        endNode = self.graph.getNode(goal.position)

        if startNode == endNode:
            return goal

        path = pathfindAStar(self.graph, startNode, endNode, self.heuristic)
        firstNode = path[0].to_node
        position = self.graph.getPosition(firstNode)
        goal.position = position
        goal.hasPosition = True
        return goal

class Constraint:
    def willViolate(self, path):
        raise NotImplementedError

    def suggest(self, path, kinematic, goal):
        raise NotImplementedError

#Evitar obstaculos circulares
class AvoidObstacleConstraint(Constraint):
    def __init__(self, center, radius, margin=1.2):
        self.center = center
        self.radius = radius
        self.margin = margin
        self.problemIndex = None
    
    #Verifica se algum segmento de caminho colide com o obstáculo
    def willViolate(self, path):
        for i, segment in enumerate(path):
            if distancePointToSegment(self.center, segment) < self.radius:
                self.problemIndex = i
                return True
        return False

    #Sugere nova posição para evitar colisão
    def suggest(self, path, kinematic, goal):
        segment = path[self.problemIndex]
        closest = closestPointOnSegment(segment, self.center)

        if closest.length() == 0:
            dirn = segment.end - segment.start
            newDirn = anyVectorAtRightAngles(dirn)
            newPt = self.center + newDirn * self.radius * self.margin
        else:
            newPt = self.center + (closest - self.center) * self.radius * self.margin / closest.length()

        goal.position = newPt
        goal.hasPosition = True
        return goal

def distancePointToSegment(point, segment):
    p = point
    a, b = segment.start, segment.end
    ab = b - a
    t = max(0, min(1, (p - a).dot(ab) / ab.length_squared()))
    projection = a + ab * t
    return (p - projection).length()

def closestPointOnSegment(segment, point):
    a, b = segment.start, segment.end
    ab = b - a
    t = max(0, min(1, (point - a).dot(ab) / ab.length_squared()))
    return a + ab * t

def anyVectorAtRightAngles(v):
    return Vector2(-v.y, v.x)

def pathfindAStar(graph, start, end, heuristic):
    """
    Retorna um "caminho" fictício para teste.
    Cada item deve ter atributo `to_node`.
    """
    class NodeWrapper:
        def __init__(self, to_node):
            self.to_node = to_node

    return [NodeWrapper(end)]  # caminho direto do start para end
