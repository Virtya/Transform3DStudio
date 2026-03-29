import numpy as np
from matrix import Matrix


class Camera3D:
    def __init__(self, L, R, B, T, W, H, near=1, far=100):
        self.L, self.R, self.B, self.T = L, R, B, T
        self.W, self.H = W, H
        self.near, self.far = near, far

        # Матрицы перехода
        self.world_to_view_matrix = np.eye(4)  # Матрица мировых -> видовых
        self.view_to_norm_matrix = np.eye(4)  # Матрица видовых -> нормализованных
        self.norm_to_screen_matrix = np.eye(4)  # Матрица нормализованных -> экранных

        self.is_dragging = False
        self.last_mouse_x = None
        self.last_mouse_y = None

        # Параметры для вращения
        self.is_rotating = False
        self.rotation_start_x = None
        self.rotation_start_y = None

        self.update_matrices()

    def update_matrices(self):
        """Обновляет матрицы перехода при изменении параметров камеры."""
        # Мировые -> Видовые
        self.world_to_view_matrix = np.eye(4)

        # Видовые -> Нормализованные (используем параметры камеры: L, R, B, T, near, far)
        self.view_to_norm_matrix = np.array([
            [2 / (self.R - self.L), 0, 0, -(self.R + self.L) / (self.R - self.L)],
            [0, 2 / (self.T - self.B), 0, -(self.T + self.B) / (self.T - self.B)],
            [0, 0, 2 / (self.far - self.near), -(self.far + self.near) / (self.far - self.near)],
            [0, 0, 0, 1]
        ])

        # Нормализованные -> Экранные: Используем размеры экрана (W, H)
        self.norm_to_screen_matrix = np.array([
            [self.W / 2, 0, 0, self.W / 2],
            [0, -self.H / 2, 0, self.H / 2],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ])

    def world_to_screen(self, vertex):
        """Переводит координаты из мировых в экранные."""
        # Преобразование через последовательность матриц: World -> View -> Norm -> Screen
        world_vertex = np.array(vertex)
        if len(world_vertex) == 3:  # Добавляем однородную координату, если её нет
            world_vertex = np.append(world_vertex, 1)
        view_vertex = self.world_to_view_matrix @ world_vertex
        norm_vertex = self.view_to_norm_matrix @ view_vertex
        screen_vertex = self.norm_to_screen_matrix @ norm_vertex
        return int(screen_vertex[0] / screen_vertex[3]), int(screen_vertex[1] / screen_vertex[3])  # Приводим к 2D

    def screen_to_world(self, screen_x, screen_y):
        """Преобразует экранные координаты в мировые с учётом текущей матрицы камеры."""
        # Преобразование из экранных в нормализованные координаты
        screen_vertex = np.array([screen_x, screen_y, 0, 1])
        norm_vertex = np.linalg.inv(self.norm_to_screen_matrix) @ screen_vertex
        # Преобразование из нормализованных в видовые координаты
        view_vertex = np.linalg.inv(self.view_to_norm_matrix) @ norm_vertex
        # Преобразование из видовых в мировые координаты
        world_vertex = np.linalg.inv(self.world_to_view_matrix) @ view_vertex

        return world_vertex[:3]  # Возвращаем X, Y, Z

    def move(self, dx, dy):
        """Перемещает камеру (изменение мировых координат через матрицу)."""
        translation_matrix = Matrix.translation(dx, dy, 0)
        self.world_to_view_matrix = translation_matrix @ self.world_to_view_matrix

    def drag(self, event):
        if self.is_dragging:
            dx = (event.x - self.last_mouse_x) / self.W * (self.R - self.L)
            dy = (self.last_mouse_y - event.y) / self.H * (self.T - self.B)
            self.move(dx, dy)
            self.last_mouse_x = event.x
            self.last_mouse_y = event.y

    def stop_drag(self, event):
        """Метод для остановки перетаскивания."""
        self.is_dragging = False

    def start_drag(self, event):
        """Метод для начала перетаскивания камеры."""
        self.is_dragging = True
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y

    def resize(self, width, height):
        """Метод для изменения размеров окна камеры с масштабированием модели."""
        aspect_ratio_old = self.W / self.H
        aspect_ratio_new = width / height

        # Сохраняем масштаб по вертикали и подстраиваем горизонтальные границы
        if aspect_ratio_new > aspect_ratio_old:
            delta = (self.T - self.B) * (aspect_ratio_new - aspect_ratio_old) / 2
            self.L -= delta
            self.R += delta
        else:
            delta = (self.R - self.L) * (aspect_ratio_old / aspect_ratio_new - 1) / 2
            self.B -= delta
            self.T += delta

        # Обновляем размеры окна
        scale_factor = width / self.W  # Масштабируем модель в зависимости от ширины
        self.W = width
        self.H = height

        # Масштабируем модель
        scaling_matrix = Matrix.scale(scale_factor, scale_factor, scale_factor)
        self.world_to_view_matrix = scaling_matrix @ self.world_to_view_matrix

        # Пересчитываем матрицы перехода
        self.update_matrices()

    def zoom(self, scale_factor, mouse_x, mouse_y):
        """Масштабирует камеру с учётом точки под курсором."""
        # Преобразуем координаты курсора из экранных в мировые
        world_coords = self.screen_to_world(mouse_x, mouse_y)

        world_x, world_y, world_z = world_coords[:3]

        # Определяем текущую ориентацию камеры (с учётом поворотов)
        translation_to_center = Matrix.translation(-world_x, -world_y, -world_z)
        translation_back = Matrix.translation(world_x, world_y, world_z)
        scaling_matrix = Matrix.scale(scale_factor, scale_factor, scale_factor)

        # Применяем масштабирование с учётом текущей матрицы камеры
        self.world_to_view_matrix = (
                self.world_to_view_matrix @ translation_to_center @ scaling_matrix @ translation_back
        )

    def start_rotation(self, event):
        """Начало вращения (ПКМ)."""
        self.is_rotating = True
        self.rotation_start_x = event.x
        self.rotation_start_y = event.y

    def rotate(self, event):
        """Обработка вращения сцены при зажатой ПКМ."""
        if not self.is_rotating:
            return

        # Разница в пикселях между текущей позицией мыши и начальной
        delta_x = event.x - self.rotation_start_x
        delta_y = event.y - self.rotation_start_y

        # Чувствительность вращения
        sensitivity = 200  # Чем больше значение, тем медленнее вращение
        angle_x = -delta_y * np.pi / sensitivity
        angle_y = -delta_x * np.pi / sensitivity

        # Матрицы вращения вокруг глобального центра сцены (0,0,0)
        rotation_matrix_x = Matrix.rotation_x(angle_x)
        rotation_matrix_y = Matrix.rotation_y(angle_y)

        # Применяем вращение только через матрицы вращения
        self.world_to_view_matrix = (
                self.world_to_view_matrix @ rotation_matrix_x @ rotation_matrix_y
        )

        # Обновляем начальные координаты мыши для следующего шага
        self.rotation_start_x = event.x
        self.rotation_start_y = event.y

    def stop_rotation(self, event):
        """Окончание вращения (ПКМ)."""
        self.is_rotating = False
        self.rotation_start_x = None
        self.rotation_start_y = None

    def draw_axes(self, canvas):
        axis_length = 3

        """Рисует трёхмерные координатные оси."""
        origin = [0, 0, 0, 1]
        x_axis = [axis_length, 0, 0, 1]
        y_axis = [0, axis_length, 0, 1]
        z_axis = [0, 0, axis_length, 1]

        # Преобразуем точки в экранные координаты
        origin_screen = self.world_to_screen(origin)
        x_axis_screen = self.world_to_screen(x_axis)
        y_axis_screen = self.world_to_screen(y_axis)
        z_axis_screen = self.world_to_screen(z_axis)

        # Рисуем оси
        canvas.draw_line(origin_screen[0], origin_screen[1], x_axis_screen[0], x_axis_screen[1], color="red")
        canvas.draw_line(origin_screen[0], origin_screen[1], y_axis_screen[0], y_axis_screen[1], color="green")
        canvas.draw_line(origin_screen[0], origin_screen[1], z_axis_screen[0], z_axis_screen[1], color="blue")

        # Рисуем числа на осях
        tick_interval = 0.5  # Интервал между отметками в мировых координатах

        # ===== Отметки на оси X =====
        x = tick_interval
        while x <= axis_length:
            screen_coords = self.world_to_screen([x, 0, 0, 1])
            canvas.draw_text(screen_coords[0], screen_coords[1] + 10, f"{x:.1f}", color="red")  # Сдвиг вниз для X
            x += tick_interval

        # ===== Отметки на оси Y =====
        y = tick_interval
        while y <= axis_length:
            screen_coords = self.world_to_screen([0, y, 0, 1])
            canvas.draw_text(screen_coords[0] - 10, screen_coords[1], f"{y:.1f}", color="green")  # Сдвиг влево для Y
            y += tick_interval

        # ===== Отметки на оси Z =====
        z = tick_interval
        while z <= axis_length:
            screen_coords = self.world_to_screen([0, 0, z, 1])
            canvas.draw_text(screen_coords[0] + 10, screen_coords[1], f"{z:.1f}", color="blue")  # Сдвиг вправо для Z
            z += tick_interval
