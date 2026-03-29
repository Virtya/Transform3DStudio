class Scene3D:
    def __init__(self, camera, models):
        self.camera = camera
        self.models = models

    def render(self, canvas):
        canvas.clear()
        self.camera.draw_axes(canvas)
        for model in self.models:
            for edge in model.get_edges():
                start_screen = self.camera.world_to_screen(edge[0])
                end_screen = self.camera.world_to_screen(edge[1])
                canvas.draw_line(start_screen[0], start_screen[1], end_screen[0], end_screen[1])