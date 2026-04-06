from manim import *
class GeneratedScene(Scene):
    def construct(self):
        rectangle = Rectangle(height=3, width=4)
        self.play(Create(rectangle), run_time=3)
        self.wait(1)