from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import ObjectProperty
from kivy.graphics import Color, Mesh, Rectangle
from math import cos, sin, pi
from kivy.clock import Clock
from functools import partial

from GUI.icon_button import IconButton


class RatingPopup(ModalView):
    def __init__(self, **kwargs):
        super(RatingPopup, self).__init__(**kwargs)
        self.star_buttons = []
        for i in range(5):
            butt = StarButton(pos=(100, 100))#pos_hint={"center_x": 0.5, "center_y": 0.5})
            self.rating_stars.add_widget(butt)
            self.star_buttons.append(butt)


class StarButton(ButtonBehavior, Widget):

    star_color = ObjectProperty((1, 1, 0))

    def __init__(self, **kwargs):
        super(StarButton, self).__init__(**kwargs)

        self.bind(star_color=lambda obj, nv: self.update_star())
        self.bind(pos=lambda obj, nv: self.update_star())
        self.bind(size=lambda obj, nv: self.update_star())

        self.update_star()

    def update_star(self):
        self.canvas.clear()
        self.canvas.add(Color(*self.star_color))
        self.canvas.add(self.build_star())

    def build_star(self):
        vertices = [self.center_x, self.center_y, 0, 0]
        indices = [0]
        theta_step = pi / 5
        theta_start = pi / 2
        max_radius = min([self.height, self.width]) / 2
        for i in range(10):
            radius_multiplier = max_radius * (1 + ((i + 1) % 2)) / 2
            x = self.center_x + radius_multiplier * cos(theta_start + i * theta_step)
            y = self.center_y + radius_multiplier * sin(theta_start + i * theta_step)
            vertices.extend([x, y, 0, 0])
            indices.append(i + 1)
        indices.append(1)

        return Mesh(vertices=vertices, indices=indices, mode="triangle_fan")
