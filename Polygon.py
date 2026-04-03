from Vector3d import Vector3d
import tkinter as tk
from ClipPolygons import clip_polygon


class Polygon:
    def __init__(self, in_points, canvas:tk.Canvas, color:str="#00aa00", n:Vector3d=None, outline:str='#000000'):
        self.points = in_points
        self.canvas = canvas
        self.color = color
        self.n = n
        self.outline = outline
        if self.n is None:
            self.norm()

    def __str__(self):
        return "points=[" + ", ".join([str(self.points[i]) for i in range(len(self.points))]) + "] color=" + str(self.color) + " n=" + str(self.n) + "||||"


    def __mul__(self, c):
        return Polygon([pt * c for pt in self.points], self.canvas, self.color, self.n)

    def average(self):
        if len(self.points) == 0:
            return Vector3d(0, 0, 0)
        res = Vector3d(0, 0, 0)
        for pt in self.points:
            res = res + pt
        return res / len(self.points)

    def norm(self, c=1):
        if len(self.points) < 3: return self
        for i in range(2, len(self.points)):
            if (self.points[i] - self.points[i - 1]).angle(self.points[i - 2] - self.points[i - 1]) != 1:
                res = ((self.points[i] - self.points[i - 1]).cross(
                    self.points[i - 2] - self.points[i - 1]) - self.average()).normalize()
                if res.length > 1e-10:
                    self.n = res.normalize()
                    if c < 0:
                        self.n = self.n * -1
                return self
        if (self.points[-2] - self.points[-1]).angle(self.points[0] - self.points[-1]) != 1:
            res = (self.points[-1] + (self.points[-2] - self.points[-1]).cross(
                self.points[0] - self.points[-1])).normalize()
            if res.length > 1e-10:
                self.n = res.normalize()
                if c < 0:
                    self.n = self.n * -1
        return self


    def draw(self, in_camera, screen_size:tuple=None, canvas_to_draw:tk.Canvas=None):
        if self.n is not None and self.n.scal(in_camera.pos - self.average()) < 0:
            return
        if canvas_to_draw is None:
            canvas_to_draw = self.canvas
        if screen_size is None:
            screen_size = (canvas_to_draw.winfo_width(), canvas_to_draw.winfo_height())

        # отсекаем полигон по плоскости камеры
        clipped_points = clip_polygon(in_camera.look, in_camera.pos + in_camera.look * in_camera.screen_dist, self)
        if len(clipped_points) < 3:
            return

        # проецируем точки на экран
        draw_points = []
        for point in clipped_points:
            projected = in_camera.get_point(point)
            if projected is not None:
                draw_points.append((projected.x + screen_size[0] // 2, projected.y + screen_size[1] // 2))

        if len(draw_points) >= 3:
            try:
                if self.outline is not None:
                    canvas_to_draw.create_polygon(*draw_points, fill=self.color, outline=self.outline)
                else:
                    canvas_to_draw.create_polygon(*draw_points, fill=self.color)
            except Exception as ex:
                print(f'draw error: {ex}')