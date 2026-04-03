import math

from Vector3d import Vector3d


class Camera:
    def __init__(self, pos=(0, 0, 0), look=(1, 0, 0), world_up=(0, 0, 1), screen_dist=400):
        self.pos = Vector3d(pos[0], pos[1], pos[2])
        self.world_up = Vector3d(world_up[0], world_up[1], world_up[2]).normalize()
        self.screen_dist = screen_dist
        self.right, self.up, self.look = None, None, None
        self.yaw, self.pitch = 0, 0
        self.set_look_direction(look)

    def set_look_direction(self, direction):
        self.look = Vector3d(direction[0], direction[1], direction[2]).normalize()
        self.right = self.look.cross(self.world_up).normalize()
        self.up = self.right.cross(self.look).normalize()

    def rotate(self, delta_x, delta_y, sensitivity=0.003):
        self.yaw += delta_x * sensitivity
        self.pitch += delta_y * sensitivity
        max_pitch = math.pi / 2 - 0.1
        self.pitch = max(-max_pitch, min(max_pitch, self.pitch))

        forward = Vector3d(1, 0, 0)

        # yaw - вращение вокруг world_up (вращение по горизонтали)
        if abs(self.yaw) > 1e-6:
            forward = forward.rotate_around(self.world_up, self.yaw)

        # вычисляем right для pitch — перпендикулярный forward и world_up
        right = forward.cross(self.world_up)
        if right.length < 1e-6:
            right = Vector3d(0, 1, 0)

        # pitch - вращение вокруг right (вертикальное вращение)
        if abs(self.pitch) > 1e-6:
            forward = forward.rotate_around(right, self.pitch)

        self.set_look_direction((forward.x, forward.y, forward.z))

    def get_point(self, point):
        to_point = point - self.pos
        depth = to_point.scal(self.look)
        if depth <= 1e-4:
            return None
        projected = to_point * (self.screen_dist / depth)
        return Vector3d(projected.scal(self.right), -projected.scal(self.up), 0)
