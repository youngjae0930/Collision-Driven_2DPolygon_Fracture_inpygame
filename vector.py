import math

class Vector2D:
    def __init__(self, x=0, y=0):
        self.x = float(x)
        self.y = float(y)

    def add(self, other):
        return Vector2D(self.x + other.x, self.y + other.y)

    def sub(self, other):
        return Vector2D(self.x - other.x, self.y - other.y)

    def mul(self, other):
        return Vector2D(self.x * other, self.y * other)

    def div(self, other):
        return Vector2D(self.x / other, self.y / other)

    def __getitem__(self, index):
        if index == 0:
            return self.x
        elif index == 1:
            return self.y
        else:
            raise IndexError("Index out of range")

    def __add__(self, other):
        return self.add(other)

    def __sub__(self, other):
        return self.sub(other)

    def __mul__(self, other):
        return self.mul(other)

    def __truediv__(self, other):
        return self.div(other)

    def dot(self, other):
        return self.x * other.x + self.y * other.y

    def cross(self, other):
        return self.x * other.y - self.y * other.x

    def magnitude(self):
        return math.sqrt(self.x**2 + self.y**2)

    def normalize(self):
        mag = self.magnitude()

        if mag == 0:
            return Vector2D(0, 0)
        
        return Vector2D(self.x / mag, self.y / mag)

    def rotate(self, angle, in_radians=True):
        if not in_radians:
            angle = math.radians(angle)

        cos = math.cos(angle)
        sin = math.sin(angle)
        x = self.x * cos - self.y * sin
        y = self.x * sin + self.y * cos
        return Vector2D(x, y)
