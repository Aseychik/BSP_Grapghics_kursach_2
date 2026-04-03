import random
import numpy as np
from BinTree import Tree
from Polygon import Polygon
from Vector3d import Vector3d
from delta_config import split_delta, clip_dist_delta
from ClipPolygons import clip_polygon_two_lists
from MapClasses import MapMatrix
from Light import Light
from BinTree import Tree, Node


def get_vec_from_str(string):
    return Vector3d(float(string[0]), float(string[1]), float(string[2]))


def import_from_file(filename):
    try:
        if filename.split('.')[-1] == 'obj':
            res_map = MapMatrix(
                [Light([0, 0, 2000], 1000, [255, 255, 255]),
                 Light([-2000, -300, 2000], 1000, [255, 50, 50]),
                 Light([-950, 700, 450], 500, [50, 50, 200])])
            res_map.import_from_obj(filename)
            res_map.transpose_map([-1000, 0, 1000], [1000, 1000, 1000])
            return res_map.get_polygons(), False
        elif filename.split('.')[-1] == 'bspt':
            with open(filename, 'r') as f:
                line = f.readline().strip().split('|')
                if not line:
                    raise Exception(f'empty file: {filename}')
                data = None
                if line[0] == 'None':
                    raise Exception('root cant be None!')
                elif line[0] == 'Polygon':
                    count_points = int(line[1])
                    data = Polygon(
                        canvas=None,
                        in_points=[get_vec_from_str(line[2 + i].split(' ')) for i in range(count_points)],
                        n=get_vec_from_str(line[2 + count_points].split(' ')),
                        color=line[3 + count_points],
                        outline=line[4 + count_points]
                    )
                if data is None:
                    raise Exception('wrong type of vertex data at begin of the file')

                line_numb = 1
                bin_tree = Tree(Node(data=data))
                stack = [(bin_tree.root, 0)]
                line = f.readline()
                while line and len(stack) > 0:
                    vert = stack.pop()
                    line = line.strip().split('|')
                    if line[0] == 'None':
                        if vert[1] == 0:
                            stack.append((vert[0], 1))
                    elif line[0] == 'Polygon':
                        count_points = int(line[1])
                        polygon = Polygon(
                            canvas=None,
                            in_points=[get_vec_from_str(line[2 + i].split(' ')) for i in range(count_points)],
                            n=get_vec_from_str(line[2 + count_points].split(' ')),
                            color=line[3 + count_points],
                            outline=line[4 + count_points]
                        )
                        if vert[1] == 0:
                            vert[0].left = Node(data=polygon)
                            stack.append((vert[0], 1))
                            stack.append((vert[0].left, 0))
                        else:
                            vert[0].right = Node(data=polygon)
                            stack.append((vert[0].right, 0))
                    else:
                        raise Exception(f'wrong type of vertex in line {line_numb}: {line[0]}')
                    line_numb += 1
                    line = f.readline()
                return bin_tree, True
        elif filename[len(filename) - 4:] == ".txt":
            with open(filename, "r") as file:
                pgns = []
                for line in file.readlines():
                    # каждая строка - количество точек | точки через | цвет | нормаль или множитель нормали
                    l = line.split('|')
                    points = [get_vec_from_str(l[i].split(' ')) for i in range(1, int(l[0]) + 1)]
                    if len(l) > int(l[0]) + 2:
                        ll = l[-1].split(' ')
                        color = l[-2].split(' ')
                        color = '#' + (("" if int(color[0]) > 15 else '0') + hex(int(color[0]))[2:]) + (
                                ("" if int(color[1]) > 15 else '0') + hex(int(color[1]))[2:]) + (
                                        ("" if int(color[2]) > 15 else '0') + hex(int(color[2]))[2:])
                        if len(ll) == 3:
                            pgns.append(Polygon(points, None, color,
                                                Vector3d(int(ll[0]), int(ll[1]), int(ll[2]))))
                        else:
                            pgns.append(Polygon(points, None, color).norm(int(ll[0])))
                return pgns, False
    except Exception as ex:
        print(f"import error: {ex}")


def get_vector_as_array(vector):
    return [vector.x, vector.y, vector.z]


def get_polygon_as_matrix(polygon):
    return np.array([get_vector_as_array(point) for point in polygon.points])


def what_intersect_matrix(plane_point, normal, polygon_matrix_in):
    eps = split_delta
    dist_eps = clip_dist_delta

    polygon_matrix = polygon_matrix_in - plane_point
    len_array = np.linalg.norm(polygon_matrix.T, axis=0)
    len_array[len_array == 0] = 1
    distances = np.dot(normal, polygon_matrix.T / len_array)
    dist_to_plane = np.abs(np.sum(normal * polygon_matrix, axis=1)) * np.sign(distances)
    if np.all(distances >= -eps) or np.all(dist_to_plane >= -dist_eps):
        return 0
    if np.all(distances <= eps) or np.all(dist_to_plane <= dist_eps):
        return 1
    return 2


def generate_color():
    color = (random.randint(a=0, b=255), random.randint(a=0, b=255), random.randint(a=0, b=255))
    return '#' + (("" if int(color[0]) > 15 else '0') + hex(int(color[0]))[2:]) + (
            ("" if int(color[1]) > 15 else '0') + hex(int(color[1]))[2:]) + (
            ("" if int(color[2]) > 15 else '0') + hex(int(color[2]))[2:])


def optimize_add_list_matrix(polygons, different_colors=False):
    count_polygons = len(polygons)
    matrix_polygons = [get_polygon_as_matrix(pol) for pol in polygons]

    # создание матрицы пересечений и расположений (0 - по нормали, 1 - против нормали, 2 - пересекается)
    intersect_matr = np.zeros((count_polygons, count_polygons), dtype=int)
    for i in range(count_polygons):
        plane_point = np.array(get_vector_as_array(polygons[i].points[0]))
        plane_normal = np.array(get_vector_as_array(polygons[i].n.normalize()))
        for j in range(count_polygons):
            if i != j:
                intersect_matr[i, j] = what_intersect_matrix(plane_point, plane_normal, matrix_polygons[j])

    print(intersect_matr)
    # list (но используется как стек) с матрицами (вместо рекурсивного решения)
    queue = [(intersect_matr, np.array(polygons))]
    # итоговый список полигонов
    end_queue = []
    # словарь, отвечающий за то, (не) был ли добавлен полигон
    is_not_added = {pol: True for pol in polygons}

    # берём элементы из очереди пока они есть
    while len(queue) != 0:
        # берём первый элемент из очереди (матрица, array полигонов)
        matrix, polygons_arr = queue.pop()
        if len(polygons_arr) == 0:
            continue
        if len(polygons_arr) == 1:
            if is_not_added.setdefault(polygons_arr[0], True) and polygons_arr[0] is not None:
                end_queue.append(polygons_arr[0])
                is_not_added[polygons_arr[0]] = False

        # поиск элемента с наименьшим количеством пересечений
        intersect_count_matr = np.sum(matrix == 2, axis=1)
        min_intersect_count = intersect_count_matr.min()
        ind = 0
        while intersect_count_matr[ind] != min_intersect_count:
            ind += 1

        # маски полигонов, которые пойдут в условно левый список (по направлению нормали)
        left_matr_mask = matrix[ind] % 2 == 0
        left_matr_mask[ind] = False

        # маски полигонов, которые пойдут в условно правый список (против направления нормали)
        right_matr_mask = matrix[ind] > 0
        right_matr_mask[ind] = False

        # добавление выбранного полигона в итоговый список
        if is_not_added.setdefault(polygons_arr[ind], True) and polygons_arr[ind] is not None:
            end_queue.append(polygons_arr[ind])
            is_not_added[polygons_arr[ind]] = False

        clipped_polygons_points = [(clip_polygon_two_lists(polygons_arr[ind], polygon), polygon) for polygon in
                                   polygons_arr[matrix[ind] == 2]]
        left_array_clipped_polygons = [
            Polygon(i[0][0], i[1].canvas, color=generate_color() if different_colors else i[1].color,
                    n=i[1].n.copy()) if i[0][0] else None for i in
            clipped_polygons_points]

        right_array_clipped_polygons = [
            Polygon(i[0][1], i[1].canvas, color=i[1].color, n=i[1].n.copy()) if i[0][1] else None for i in
            clipped_polygons_points]

        polygons_arr[matrix[ind] == 2] = np.array(left_array_clipped_polygons)
        left_matr_mask[polygons_arr == None] = False
        queue.append((matrix[:, left_matr_mask][left_matr_mask], polygons_arr[left_matr_mask]))

        polygons_arr[matrix[ind] == 2] = np.array(right_array_clipped_polygons)
        right_matr_mask[polygons_arr == None] = False
        queue.append((matrix[:, right_matr_mask][right_matr_mask], polygons_arr[right_matr_mask]))
        print('left:')
        print(matrix[:, left_matr_mask][left_matr_mask])
        print('right:')
        print(matrix[:, right_matr_mask][right_matr_mask])

    return end_queue


def load_map(filename, different_colors=False):
    pl = import_from_file(filename)
    if pl is None: return
    if pl[1]:
        return pl[0]
    pl = pl[0]
    optimized = optimize_add_list_matrix(pl, different_colors)
    print('начало отсортированной очереди')
    for i in range(len(optimized)):
        print(f'{i}) {optimized[i]}')
    print('конец отсортированной очереди')
    pl = optimized
    tree = Tree()
    cnt = 0
    for pol in pl:
        print(f"{cnt}) " + str(pol))
        cnt += 1
        tree.add(pol, different_colors)
    print("print tree start")
    tree.print_tree()
    t = tree.get_nodes()
    print("len: " + str(len(t)))
    for i in t:
        print(i)
    return tree
