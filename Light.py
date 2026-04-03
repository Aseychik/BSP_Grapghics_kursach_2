import numpy as np


def to_hex(color):
    res = '#'
    for i in range(3):
        if color[i] < 16:
            res += '0'
        if color[i] > 255:
            res += 'ff'
        else:
            res += hex(color[i])[2:]
    return res


class Light:
    def __init__(self, pos, power, color=(255, 255, 255)):
        self.pos = np.array(pos)
        self.power = power
        self.color = np.array(list(color))

    def get_color_for_polygon_matrix(self, matrix):
        res = np.sum(np.linalg.norm(matrix - self.pos, axis=1)) / matrix.shape[0]
        if res < 1e-4:
            return self.color[:]
        return np.array(self.color * ((self.power / res) ** 2), dtype=int)
