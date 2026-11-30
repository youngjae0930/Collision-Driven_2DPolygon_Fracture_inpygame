import math
from vector import Vector2D

class Body:
    def __init__(self, x, y, is_static=False):
        self.center = Vector2D(x, y)
        self.angle = 0
        self.velocity = Vector2D(0, 0)
        self.angular_velocity = 0
        self.is_static = is_static

    def update(self, dt, gravity=0):
        if self.is_static:
            return
        
        self.velocity.y += gravity * dt
        self.center += self.velocity * dt
        self.angle += self.angular_velocity * dt


class Polygon(Body):
    def __init__(self, x, y, vertices, is_static=False):
        super().__init__(x, y, is_static)
        centroid = (sum(vertex[0] for vertex in vertices) / len(vertices), sum(vertex[1] for vertex in vertices) / len(vertices))
        self.local_vertices = [Vector2D(vertex[0] - centroid[0], vertex[1] - centroid[1]) for vertex in vertices]

    def get_vertices(self):
        return [vertex.rotate(self.angle).add(self.center) for vertex in self.local_vertices]

    def rotate(self, angle, in_radians=True):
        if not in_radians:
            angle = math.radians(angle)

        self.angle += angle
