import tkinter as tk
import json
from Camera import Camera
from CanvasPanel import CanvasPanel
from SettingsPanel import SettingsPanel
from TreeFilesTools import export_bin_tree
from tkinter import filedialog


class MainClass:
    def __init__(self, root_in):
        self.root = root_in

        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=0, minsize=200)
        self.configuration = {'files': []}
        self.load_config()
        self.binTree = None

        # фрейм для canvas
        self.canvas_frame = tk.Frame(root)
        self.canvas_frame.grid(row=0, column=0, sticky='nsew')

        # переменная класса для Canvas
        self.canvas_class = CanvasPanel(self.canvas_frame, self)
        self.canvas_class.canvas.update()
        self.camera = Camera((0, 0, 0))

        # фрейм с настройками и виджетами отладки
        self.settings_frame = tk.LabelFrame(root, text="settings", width=200)
        self.settings_frame.grid(row=0, column=1, sticky='ns')
        self.settings_frame.pack_propagate(False)
        self.settings_class = SettingsPanel(self.settings_frame, self)

        # переменные для управления камерой
        self.move_speed = [30, 30]
        self.is_grabbed = False
        self.center_canvas = (0, 0)
        self.update_canvas_center()
        self.last_pos = (0, 0)
        self.timer_started = False
        self.set_binds()
        self.is_need_to_draw = True
        self.draw_time = 20

    def set_binds(self):
        def gen_func1(a, b):
            if b == 0:
                def new_func(*k):
                    self.canvas_class.canvas.focus_set()
                    self.camera.pos = self.camera.pos + self.camera.look * a
                    self.is_need_to_draw = True
            elif a == 0:
                def new_func(*k):
                    self.canvas_class.canvas.focus_set()
                    self.camera.pos = self.camera.pos + self.camera.right * b
                    self.is_need_to_draw = True
            else:
                def new_func(*k):
                    self.canvas_class.canvas.focus_set()
                    self.camera.pos = self.camera.pos + self.camera.look * a + self.camera.right * b
                    self.is_need_to_draw = True
            return new_func

        self.root.bind('<Escape>', self.realize_cursor)
        self.root.bind('<Return>', self.draw_scene)
        self.root.bind('<KeyPress-s>', gen_func1(-self.move_speed[0], 0))
        self.root.bind('<KeyPress-w>', gen_func1(self.move_speed[0], 0))
        self.root.bind('<KeyPress-d>', gen_func1(0, self.move_speed[1]))
        self.root.bind('<KeyPress-a>', gen_func1(0, -self.move_speed[1]))

    def save_config(self):
        try:
            with open('config.json', 'w', encoding='utf-8') as file:
                json.dump(self.configuration, file, ensure_ascii=False, indent=4)
        except Exception as ex:
            print(f'Ошибка сохранения конфига: {ex}')

    def save_bin_tree_in_file(self):
        try:
            res = filedialog.asksaveasfilename(defaultextension='.bspt')
            if res:
                export_bin_tree(self.binTree, res)
                print('Карта успешно сохранена в двоичное дерево')
        except Exception as ex:
            print(f'Ошибка экспорта карты в .bspt: {ex}')

    def load_config(self):
        try:
            with open('config.json', 'r', encoding='utf-8') as file:
                self.configuration = json.load(file)
        except Exception as ex:
            print(f'Ошибка загрузки конфига: {ex}')

    # обновление позиции центра canvas
    def update_canvas_center(self):
        self.canvas_class.canvas.update()
        self.center_canvas = (self.canvas_class.canvas.winfo_width() // 2, self.canvas_class.canvas.winfo_height() // 2)

    # функция для фиксирования курсора на canvas
    def grab_cursor(self):
        if not self.is_grabbed:
            self.is_grabbed = True
            print("Отпустить курсор (Esc)")

            self.update_canvas_center()
            # ставит координаты курсора в центр canvas
            self.last_pos = self.center_canvas
            self.root.event_generate('<Motion>', warp=True, x=self.center_canvas[0], y=self.center_canvas[1])
            self.start_draw()

    # отпустить курсор
    def realize_cursor(self, *k):
        if self.is_grabbed:
            self.is_grabbed = False
            self.timer_started = False
            print('курсор отпущен')

    def on_mouse_move(self, event):
        if self.is_grabbed:
            # смещение относительно предыдущей позиции
            delta_x = event.x - self.last_pos[0] + 5
            delta_y = event.y - self.last_pos[1] + 5

            self.update_canvas_center()
            self.last_pos = self.center_canvas
            self.camera.rotate(-delta_x, -delta_y, sensitivity=0.003)
            self.is_need_to_draw = True
            self.root.event_generate('<Motion>', warp=True, x=self.last_pos[0], y=self.last_pos[1])

    def start_draw(self):
        if self.is_grabbed and not self.timer_started:
            self.timer_started = True
            self.timer_func()

    def timer_func(self):
        if self.is_grabbed and self.timer_started:
            if self.is_need_to_draw:
                self.draw_scene()
                self.is_need_to_draw = False
            self.root.after(self.draw_time, self.timer_func)

    def draw_scene(self, *k):
        if self.binTree is not None:
            self.canvas_class.label_text['text'] = \
                f'Camera position: {int(self.camera.pos.x)}, {int(self.camera.pos.y)}, {int(self.camera.pos.z)}'
            self.canvas_class.canvas.delete('all')
            self.binTree.draw(self.camera, self.canvas_class.canvas)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("3D Tkinter")
    root.geometry("800x500")
    root.minsize(650, 450)

    main = MainClass(root)

    root.mainloop()
