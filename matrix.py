import numpy as np


class Matrix:
    @staticmethod
    def translation(dx, dy, dz):
        return np.array([
            [1, 0, 0, dx],
            [0, 1, 0, dy],
            [0, 0, 1, dz],
            [0, 0, 0, 1]
        ])

    @staticmethod
    def scale(sx, sy, sz):
        return np.array([
            [sx, 0,  0,  0],
            [0,  sy, 0,  0],
            [0,  0,  sz, 0],
            [0,  0,  0,  1]
        ])

    @staticmethod
    def rotation_y(theta):
        cos_t = np.cos(theta)
        sin_t = np.sin(theta)
        return np.array([
            [cos_t,  0, sin_t, 0],
            [0,      1, 0,     0],
            [-sin_t, 0, cos_t, 0],
            [0,      0, 0,     1]
        ])

    @staticmethod
    def rotation_x(theta):
        """Вращение вокруг оси X на угол theta (в радианах)."""
        cos_t = np.cos(theta)
        sin_t = np.sin(theta)
        return np.array([[1, 0, 0, 0],
                         [0, cos_t, -sin_t, 0],
                         [0, sin_t, cos_t, 0],
                         [0, 0, 0, 1]])

    @staticmethod
    def rotation_z(theta):
        """Вращение вокруг оси Z на угол theta (в радианах)."""
        cos_t = np.cos(theta)
        sin_t = np.sin(theta)
        return np.array([[cos_t, -sin_t, 0, 0],
                         [sin_t, cos_t, 0, 0],
                         [0, 0, 1, 0],
                         [0, 0, 0, 1]])

    @staticmethod
    def rotation_y_cos_sin(cos, sin):
        return np.array([
            [cos, 0, sin, 0],
            [0, 1, 0, 0],
            [-sin, 0, cos, 0],
            [0, 0, 0, 1]
        ])

    @staticmethod
    def rotation_x_cos_sin(cos, sin):
        return np.array([[1, 0, 0, 0],
                         [0, cos, -sin, 0],
                         [0, sin, cos, 0],
                         [0, 0, 0, 1]])

    @staticmethod
    def rotation_z_cos_sin(cos, sin):
        return np.array([[cos, -sin, 0, 0],
                         [sin, cos, 0, 0],
                         [0, 0, 1, 0],
                         [0, 0, 0, 1]])

    @staticmethod
    def reflection_xz():
        """Зеркальное отражение относительно оси X."""
        return np.array([[1, 0, 0, 0],
                         [0, -1, 0, 0],
                         [0, 0, 1, 0],
                         [0, 0, 0, 1]])

    @staticmethod
    def reflection_yz():
        """Зеркальное отражение относительно оси Y."""
        return np.array([[-1, 0, 0, 0],
                         [0, 1, 0, 0],
                         [0, 0, 1, 0],
                         [0, 0, 0, 1]])

    @staticmethod
    def reflection_xy():
        """Зеркальное отражение относительно оси Z."""
        return np.array([[1, 0, 0, 0],
                         [0, 1, 0, 0],
                         [0, 0, -1, 0],
                         [0, 0, 0, 1]])

    @staticmethod
    def rotate_edge(v1, v2, phi):
        vec_length = np.sqrt((v2[0] - v1[0]) ** 2 + (v2[1] - v1[1]) ** 2 + (v2[2] - v1[2]) ** 2)
        length_xz = np.sqrt((v2[0] - v1[0]) ** 2 + (v2[2] - v1[2]) ** 2)
        length_y = v2[1] - v1[1]
        length_x = v2[0] - v1[0]
        length_z = v2[2] - v1[2]

        cosphi = length_xz / vec_length
        sinphi = length_y / vec_length

        costetta = length_z / length_xz
        sintetta = length_x / length_xz

        translation_to_origin = Matrix.translation(-v1[0], -v1[1], -v1[2])
        rotation_y = Matrix.rotation_y_cos_sin(costetta, sintetta)
        rotation_x = Matrix.rotation_x_cos_sin(cosphi, -sinphi)
        rotation_z = Matrix.rotation_z(phi)
        rotation_x_back = Matrix.rotation_x_cos_sin(cosphi, sinphi)
        rotation_y_back = Matrix.rotation_y_cos_sin(costetta, -sintetta)
        translation_back = Matrix.translation(v1[0], v1[1], v1[2])

        return Matrix.compose_transformations(
            translation_back, rotation_y, rotation_x, rotation_z, rotation_x_back, rotation_y_back,
            translation_to_origin
        )

    @staticmethod
    def compose_transformations(*matrices):
        result = np.eye(4)
        for matrix in matrices:
            result = result @ matrix
        return result
