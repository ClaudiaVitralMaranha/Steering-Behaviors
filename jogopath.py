import pygame
from pygame.math import Vector2
import math
from SteeringBehavioius import Path, FollowPath

class SteeringOutput:
    def __init__(self):
        self.linear = Vector2(0, 0)
        self.angular = 0.0

class Target:
    def __init__(self, position):
        self.position = Vector2(position)

class Character:
    def __init__(self, position):
        self.position = Vector2(position)
        self.velocity = Vector2(0, 0)
        self.orientation = 0.0
        self.rotation = 0.0
        self.max_speed = 200.0
        self.radius = 12
        self.color = (50, 200, 255)

    def update(self, steering, dt):
        self.velocity += steering.linear * dt
        if self.velocity.length() > self.max_speed:
            self.velocity.scale_to_length(self.max_speed)
        self.position += self.velocity * dt
        if self.velocity.length_squared() > 0.0001:
            self.orientation = math.atan2(self.velocity.y, self.velocity.x)

    def draw(self, screen):
        heading = Vector2(math.cos(self.orientation), math.sin(self.orientation))
        perp = Vector2(-heading.y, heading.x)
        p1 = self.position + heading * self.radius
        p2 = self.position - heading * self.radius * 0.6 + perp * self.radius * 0.6
        p3 = self.position - heading * self.radius * 0.6 - perp * self.radius * 0.6
        pygame.draw.polygon(screen, self.color, [p1, p2, p3])


# ---------------------------------------------------------
# Jogo
# ---------------------------------------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((900, 600))
    clock = pygame.time.Clock()

    points = [
        (100, 100), (300, 80), (500, 130), (700, 100),
        (800, 300), (700, 450), (500, 500), (300, 450),
        (150, 350), (120, 250)
    ]
    path = Path(points)
    agent = Character(path.get_position(0))
    follower = FollowPath(agent, path, path_offset=1, max_acceleration=600, predict_time=0.15)

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        steering = follower.get_steering()
        agent.update(steering, dt)

        screen.fill((30, 30, 30))
        for i in range(len(path.points)):
            a = path.points[i]
            b = path.points[(i+1) % len(path.points)]
            pygame.draw.line(screen, (80, 80, 80), a, b, 2)
        for p in path.points:
            pygame.draw.circle(screen, (150, 150, 150), (int(p.x), int(p.y)), 5)

        pygame.draw.circle(screen, (255, 200, 0),
                           (int(follower.target.position.x), int(follower.target.position.y)), 6, 1)

        agent.draw(screen)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()

