import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

from MapTools import load_map
from Vector3d import Vector3d


class SettingsPanel:
    def __init__(self, root, main_class):
        self.root = root
        self.main_class = main_class
        self.selected_file = None
        self.create_widgets()

    def create_widgets(self):
        # фрейм с выбором файла со сценой, информация о нём и (возможно) настройки
        self.file_settings_frame = tk.LabelFrame(self.root, text='Model file', width=200)
        self.file_settings_frame.pack()

        # кнопка для выбора файла со сценой
        self.select_file_button = tk.Button(self.file_settings_frame, text="Open new map",
                                            command=self.select_file_button_click)
        self.select_file_button.pack()

        # Label для названия файла
        self.filename_label = tk.Label(self.file_settings_frame, text='no file')
        self.filename_label.pack()

        # словарь с короткое_имя:полный_путь
        self.files_comb_dict = {}
        for i in self.main_class.configuration['files']:
            self.files_comb_dict[i.split('/')[-1]] = i
        self.files_combobox = ttk.Combobox(self.file_settings_frame, values=list(self.files_comb_dict.keys()),
                                           state='readonly')
        self.files_combobox.pack()
        self.files_combobox.bind('<<ComboboxSelected>>', self.select_combobox)

        # кнопка для загрузки карты в дерево
        self.draw_button = tk.Button(self.file_settings_frame, text='Load map', command=self.try_load_map)
        self.draw_button.pack()
        self.res_load_file_label = tk.Label(self.file_settings_frame)
        self.res_load_file_label.pack()

        # кнопка для сохранения дерева в формате .bspt
        self.save_bin_tree = tk.Button(self.file_settings_frame, text='save map', command=self.main_class.save_bin_tree_in_file)
        self.save_bin_tree.pack()

        # фрейм для настроек / кнопок отрисовки
        self.draw_settings_frame = tk.LabelFrame(self.root, text='Draw settings')
        self.draw_settings_frame.pack()

        self.draw_button = tk.Button(self.draw_settings_frame, text='Draw', command=self.main_class.draw_scene)
        self.draw_button.pack()

        self.start_play_button = tk.Button(self.draw_settings_frame, text='play', command=self.main_class.grab_cursor)
        self.start_play_button.pack()


    def try_load_map(self):
        self.main_class.binTree = load_map(self.selected_file)
        try:
            if self.selected_file:
                self.main_class.binTree = load_map(self.selected_file)
                if self.main_class.binTree is not None:
                    print("Карта успешно загружена в дерево")
                else:
                    print("Не удалось загрузить карту")
        except Exception as ex:
            print(f"Не удалось загрузить карту: {ex}")

    # функция для бинда при выборе в Combobox
    def select_combobox(self, *k):
        try:
            # если такой файл есть в словаре, то обновляем label и переменную для выбранного файла
            if self.files_combobox.get() in self.files_comb_dict:
                self.filename_label['text'] = self.files_combobox.get()
                self.selected_file = self.files_comb_dict[self.files_combobox.get()]
        except:
            pass

    # кнопка для выбора файла сцены
    def select_file_button_click(self):
        try:
            res = filedialog.askopenfile().name
            if res:
                filename = res.split('/')[-1]
                self.filename_label['text'] = filename
                self.selected_file = res

                # если файл выбран и его нет в списке сохранённых файлов, то добавляет в список файлов
                if res not in self.main_class.configuration['files']:
                    self.main_class.configuration['files'].append(res)
                    self.main_class.save_config()
                    # добавление файла в Combobox
                    self.files_comb_dict.setdefault(filename, res)
                    self.files_combobox['text'] = filename
                    self.files_combobox['values'] = list(self.files_comb_dict.keys())
        except:
            pass
