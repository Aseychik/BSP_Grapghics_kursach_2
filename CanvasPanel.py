import tkinter as tk


class CanvasPanel:
    def __init__(self, root_in: tk.Frame, main_class):
        self.root = root_in
        self.main_class = main_class
        self.canvas = None
        self.label_text = None
        self.create_widgets()

    def create_widgets(self):
        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=0)
        self.root.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(self.root, bg="#b0e0e6")
        self.canvas.grid(row=0, column=0, sticky='nsew', padx=5, pady=(5, 0))
        self.canvas.bind('<Motion>', self.main_class.on_mouse_move)

        self.label_text = tk.Label(self.root, text="Label")
        self.label_text.grid(row=1, column=0, sticky='ew', padx=5, pady=(0, 5))
