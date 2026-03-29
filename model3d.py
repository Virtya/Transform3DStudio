import numpy as np


class Model3D:
    def __init__(self, vertices, edges):
        self.original_vertices = np.array(vertices)
        self.vertices = np.array(vertices)
        self.edges = np.array(edges)
        self.transform_matrix = np.eye(4)

    @property
    def center(self):
        # Вычисление центра как среднего арифметического координат вершин
        transformed_vertices = self.transformed_vertices()  # Преобразованные вершины
        x_coords = transformed_vertices[:, 0]
        y_coords = transformed_vertices[:, 1]
        z_coords = transformed_vertices[:, 2]
        return np.mean(x_coords), np.mean(y_coords), np.mean(z_coords)

    def apply_transformation(self, matrix, is_rotate_or_scale):
        if is_rotate_or_scale:
            # Перенос модели в начало координат (обратный трансформ от центра модели)
            translation_to_origin = np.eye(4)
            translation_to_origin[0, 3] = -self.center[0]
            translation_to_origin[1, 3] = -self.center[1]
            translation_to_origin[2, 3] = -self.center[2]

            # Перенос обратно после вращения
            translation_back = np.eye(4)
            translation_back[0, 3] = self.center[0]
            translation_back[1, 3] = self.center[1]
            translation_back[2, 3] = self.center[2]

            # Применение полной трансформации: перенос к началу -> вращение -> возврат
            self.transform_matrix = translation_back @ matrix @ translation_to_origin @ self.transform_matrix
        else:
            self.transform_matrix = matrix @ self.transform_matrix

    def transformed_vertices(self):
        return (self.transform_matrix @ self.vertices.T).T

    def get_edges(self):
        return [(self.transformed_vertices()[e[0]], self.transformed_vertices()[e[1]]) for e in self.edges]

    def reset(self):
        self.transform_matrix = np.eye(4)
        self.vertices = self.original_vertices.copy()