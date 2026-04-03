import math


class Vector3d:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z
        self.length = 0
        self.update_length()

    def __str__(self):
        return f"Vec({self.x}, {self.y}, {self.z})"

    def update_length(self):
        self.length = math.sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

    def scal(self, vec):
        return self.x * vec.x + self.y * vec.y + self.z * vec.z

    def cross(self, vec):
        return Vector3d(self.y * vec.z - self.z * vec.y, self.z * vec.x - self.x * vec.z,
                        self.x * vec.y - self.y * vec.x)

    def copy(self):
        return Vector3d(self.x, self.y, self.z)

    def rotate_around(self, axis, angle):
        axis = axis.normalize()
        cos_a = math.cos(angle)
        return self * cos_a + axis.cross(self) * math.sin(angle) + axis * (self.scal(axis) * (1 - cos_a))

    def __neg__(self):
        return Vector3d(-self.x, -self.y, -self.z)

    def angle(self, vec):
        if self.length == 0 or vec.length == 0:
            return 0
        dot = self.scal(vec)
        lengths = self.length * vec.length
        if abs(lengths) < 1e-10:
            return 0
        cos_angle = max(-1, min(1, dot / lengths))
        return math.acos(cos_angle)

    def __add__(self, other):
        return Vector3d(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Vector3d(self.x - other.x, self.y - other.y, self.z - other.z)

    def __truediv__(self, num):
        if abs(num) < 1e-10:
            raise Exception("error, div on zero")
        return Vector3d(self.x / num, self.y / num, self.z / num)

    def __mul__(self, num):
        return Vector3d(self.x * num, self.y * num, self.z * num)

    def normalize(self):
        if self.length < 1e-10:
            return self
        return self / self.length
