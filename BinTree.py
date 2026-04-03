from itertools import count
import random
import tkinter

from ClipPolygons import clip_polygon_two_lists
from Polygon import Polygon


def generate_color():
    color = (random.randint(a=0, b=255), random.randint(a=0, b=255), random.randint(a=0, b=255))
    return '#' + (("" if int(color[0]) > 15 else '0') + hex(int(color[0]))[2:]) + (
            ("" if int(color[1]) > 15 else '0') + hex(int(color[1]))[2:]) + (
            ("" if int(color[2]) > 15 else '0') + hex(int(color[2]))[2:])


class Tree:
    def __init__(self, root=None):
        self.stack = []
        self.root = root

    def get_nodes(self):
        res = []
        queue = [self.root]
        while len(queue) > 0:
            pol = queue.pop()
            if pol is not None and pol.data is not None:
                res.append(pol.data)
                if pol.left is not None:
                    queue.append(pol.left)
                if pol.right is not None:
                    queue.append(pol.right)
        return res

    def print_tree(self, level=None):
        queue = [(self.root, 0)]
        c = count(0, 1)
        while len(queue) > 0:
            pol, level_now = queue.pop()
            if pol is not None and pol.data is not None:
                if level is None or level_now == level:
                    print(f"{next(c)}) level:({level_now}) {pol.data}")
                if level is None or level_now < level:
                    if pol.left is not None:
                        queue.append((pol.left, level_now + 1))
                    if pol.right is not None:
                        queue.append((pol.right, level_now + 1))

    def add(self, in_polygon, rand=False):
        if self.root is None:
            self.root = Node(data=in_polygon)
            return

        queue = [(in_polygon, self.root)]
        while len(queue) > 0:
            polygon, node_now = queue.pop()
            left_p, right_p = clip_polygon_two_lists(node_now.data, polygon)
            if len(left_p) > 2:
                if len(right_p) < 3:
                    if node_now.left is None:
                        node_now.left = Node(data=polygon)
                    else:
                        queue.append((polygon, node_now.left))
                else:
                    if node_now.left is None:
                        node_now.left = Node(
                            data=Polygon(left_p, canvas=polygon.canvas, color=polygon.color, n=polygon.n.copy()))
                    else:
                        queue.append((Polygon(left_p, canvas=polygon.canvas, color=polygon.color, n=polygon.n.copy()),
                                      node_now.left))
                    if node_now.right is None:
                        node_now.right = Node(
                            data=Polygon(right_p, canvas=polygon.canvas,
                                         color=polygon.color if not rand else generate_color(),
                                         n=polygon.n.copy()))
                    else:
                        queue.append((Polygon(right_p, canvas=polygon.canvas,
                                              color=polygon.color if not rand else generate_color(),
                                              n=polygon.n.copy()),
                                      node_now.right))
            else:
                if node_now.right is None:
                    node_now.right = Node(data=polygon)
                else:
                    queue.append((polygon, node_now.right))


    def draw(self, in_camera, canvas: tkinter.Canvas):
        canvas.update()
        size = (canvas.winfo_width(), canvas.winfo_height())

        self.stack.append((self.root, 0))
        pos = in_camera.pos
        while len(self.stack) != 0:

            vert = self.stack.pop()
            if vert[0] is not None:
                if vert[1] == 0:
                    self.next(vert[0], pos)
                else:
                    vert[0].data.draw(in_camera, size, canvas)
                    self.stack.append((vert[0].right, 0) if vert[1] == 1 else (vert[0].left, 0))

    def next(self, vert, point):
        if vert.data.n is None:
            return
        sc = vert.data.n.scal(point - vert.data.points[0])
        if sc < 0:
            self.stack.append((vert, 1))
            self.stack.append((vert.left, 0))
        else:
            self.stack.append((vert, 2))
            self.stack.append((vert.right, 0))


class Node:
    def __init__(self, data=None, left=None, right=None):
        self.data = data
        self.left = left
        self.right = right
