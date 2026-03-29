import numpy as np
import tkinter as tk

from matrix import Matrix
from camera3d import Camera3D
from canvas3d import Canvas3D
from model3d import Model3D
from scene3d import Scene3D


current_edge = None


def on_key_press(event):
    global current_edge

    if event.keysym == "Up":
        model.apply_transformation(Matrix.translation(0, 0.1, 0), False)
    elif event.keysym == "Down":
        model.apply_transformation(Matrix.translation(0, -0.1, 0), False)
    elif event.keysym == "Left":
        model.apply_transformation(Matrix.translation(-0.1, 0, 0), False)
    elif event.keysym == "Right":
        model.apply_transformation(Matrix.translation(0.1, 0, 0), False)
    elif event.keysym == "q":
        model.apply_transformation(Matrix.rotation_y(np.pi / 18), True)
    elif event.keysym == "e":
        model.apply_transformation(Matrix.rotation_y(-np.pi / 18), True)
    elif event.keysym == "t":
        model.apply_transformation(Matrix.rotation_x(np.pi / 18), True)
    elif event.keysym == "f":
        model.apply_transformation(Matrix.rotation_x(-np.pi / 18), True)
    elif event.keysym == "y":
        model.apply_transformation(Matrix.rotation_z(np.pi / 18), True)
    elif event.keysym == "g":
        model.apply_transformation(Matrix.rotation_z(-np.pi / 18), True)
    # Ниже поворот глобальный, относительно осей
    elif event.keysym == "u":
        model.apply_transformation(Matrix.rotation_y(np.pi / 18), False)
    elif event.keysym == "h":
        model.apply_transformation(Matrix.rotation_y(-np.pi / 18), False)
    elif event.keysym == "o":
        model.apply_transformation(Matrix.rotation_x(np.pi / 18), False)
    elif event.keysym == "k":
        model.apply_transformation(Matrix.rotation_x(-np.pi / 18), False)
    elif event.keysym == "p":
        model.apply_transformation(Matrix.rotation_z(np.pi / 18), False)
    elif event.keysym == "l":
        model.apply_transformation(Matrix.rotation_z(-np.pi / 18), False)
    # Ниже масштабирование
    elif event.keysym == "w":
        model.apply_transformation(Matrix.scale(1.1, 1.1, 1.1), True)
    elif event.keysym == "s":
        model.apply_transformation(Matrix.scale(0.9, 0.9, 0.9), True)
    # Зеркальное отражение
    elif event.keysym == "z":
        model.apply_transformation(Matrix.reflection_xy(), False)
    elif event.keysym == "x":
        model.apply_transformation(Matrix.reflection_xz(), False)
    elif event.keysym == "c":
        model.apply_transformation(Matrix.reflection_yz(), False)
    # Составное преобразование: поворот влево на 10 градусов (вокруг оси y) + перенос влево (вдоль x)
    elif event.keysym == "a":
        model.apply_transformation(
            Matrix.compose_transformations(Matrix.translation(-0.1, 0, 0), Matrix.rotation_y(np.pi / 18)),
            True
        )
    # Составное преобразование: поворот вправо на 10 градусов (вокруг оси y) + перенос вправо (вдоль x)
    elif event.keysym == "d":
        model.apply_transformation(
            Matrix.compose_transformations(Matrix.translation(0.1, 0, 0), Matrix.rotation_y(-np.pi / 18)),
            True
        )
    elif event.keysym == "j":
        current_edge = [0, 1]
        v1_index, v2_index = current_edge
        vertices = model.transformed_vertices()
        v1, v2 = vertices[v1_index], vertices[v2_index]

        model.apply_transformation(Matrix.rotate_edge(v1, v2, np.pi / 18), False)
    elif event.keysym == "r":
        model.reset()


def main_loop():
    try:
        while True:
            scene.render(canvas)
            canvas.root.update_idletasks()
            canvas.root.update()
    except tk.TclError:
        print("Программа завершена")


camera = Camera3D(-1, 1, -1, 1, 800, 600)
canvas = Canvas3D(1920, 1080, camera)

vertices = [
    [-0.5, -0.5, -0.8, 1], [0.5, -0.5, -0.8, 1], [0.5, 0.5, -0.5, 1], [-0.5, 0.5, -0.5, 1],
    [-0.5, -0.5, 0.5, 1], [0.5, -0.5, 0.5, 1], [0.5, 0.5, 0.5, 1], [-0.5, 0.5, 0.5, 1]
]

edges = [
    [0, 1], [1, 2], [2, 3], [3, 0],  # Задняя грань
    [4, 5], [5, 6], [6, 7], [7, 4],  # Передняя грань
    [0, 4], [1, 5], [2, 6], [3, 7]   # Связи между гранями
]

model = Model3D(vertices, edges)
scene = Scene3D(camera, [model])

canvas.set_key_callback(on_key_press)

main_loop()
