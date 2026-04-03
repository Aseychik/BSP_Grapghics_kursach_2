import numpy as np

from Polygon import Polygon
import random
import Light

from Vector3d import Vector3d


class MapMatrix:
    def __init__(self, lights=None):
        self.points_list = []
        self.points_matrix = None
        self.normals = []
        self.polygons_normals = []
        self.polygons_list = []
        self.polygons_matrix = None
        self.colors = None
        self.lights = lights

    @staticmethod
    def generate_color():
        color = (random.randint(a=0, b=255), random.randint(a=0, b=255), random.randint(a=0, b=255))
        return '#' + (("" if int(color[0]) > 15 else '0') + hex(int(color[0]))[2:]) + (
                ("" if int(color[1]) > 15 else '0') + hex(int(color[1]))[2:]) + (
                ("" if int(color[2]) > 15 else '0') + hex(int(color[2]))[2:])

    def set_np_matrix(self):
        self.points_matrix = np.array(self.points_list)
        self.points_matrix = self.points_matrix[:, [0, 2, 1]]

    def set_polygons(self):
        self.polygons_matrix = [np.array(i) for i in self.polygons_list]

    def get_polygons(self, points=None, polygons=None, normals=None, colors=None):
        if points is None:
            points = self.points_matrix
        if polygons is None:
            polygons = self.polygons_matrix
        if normals is None:
            normals = [self.normals[i] for i in self.polygons_normals]
        if colors is None or len(colors) < len(polygons):
            if self.lights is not None:
                colors = []
                for i in range(len(polygons)):
                    color = [0, 0, 0]
                    points_matr = points[polygons[i]]
                    normal = normals[i]
                    for light in self.lights:
                        if np.sum((light.pos - points_matr[0]) * normal) >= -1:
                            new_color = light.get_color_for_polygon_matrix(points_matr)
                            for j in range(3):
                                color[j] += new_color[j]
                    colors.append(Light.to_hex(color))
            else:
                if self.colors is not None:
                    colors = self.colors
                else:
                    colors = [self.generate_color() for i in range(len(polygons))]
            self.colors = colors

        return [Polygon(in_points=[Vector3d(*point) for point in points[polygons[polygon]]],
                        canvas=None, color=colors[polygon],
                        n=Vector3d(*normals[polygon]))
                for polygon in range(len(polygons))]

    def transpose_map(self, pos, size):
        min_point = np.min(self.points_matrix, axis=0)
        max_point = np.max(self.points_matrix, axis=0)
        shift = np.array(pos) - min_point
        scale = np.min(np.array(size) / (max_point - min_point))
        self.points_matrix *= scale
        self.points_matrix += shift

    def import_from_obj(self, filename):
        try:
            with open(filename, 'r') as file:
                self.points_list = [[0, 0, 0]]
                self.normals = [[0, 0, 0]]
                self.polygons_list = []
                for s in file.readlines():
                    if s.startswith('v '):
                        self.points_list.append(list(map(float, s.split()[1:])))
                    elif s.startswith('vn '):
                        normal = list(map(float, s.split()[1:]))
                        self.normals.append([normal[0], normal[2], normal[1]])
                    elif s.startswith('f '):
                        temp = s.split()[1:]
                        if temp[0].count('/') < 2:
                            raise Exception('format file error: normals are not exists')
                        else:
                            self.polygons_normals.append(int(temp[0].split('/')[-1]))
                        self.polygons_list.append(list(map(lambda x: int(x.split('/')[0]), s.split()[1:])))
                self.set_np_matrix()
                self.set_polygons()

            return self
        except Exception as ex:
            print(f'import map error: {ex}')
