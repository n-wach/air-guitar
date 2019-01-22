from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import ObjectProperty
from kivy.graphics import Color, Mesh, Rectangle
from math import cos, sin, pi

from GUI.icon_button import IconButton


class RatingPopup(ModalView):
    def __init__(self, **kwargs):
        super(RatingPopup, self).__init__(**kwargs)
        for i in range(1, 5):
            self.rating_stars.add_widget(StarButton())


class StarButton(Widget):

    star_color = ObjectProperty(Color(1, 1, 0))

    def __init__(self, **kwargs):
        super(StarButton, self).__init__(**kwargs)
        with self.canvas:
            vertices = []
            indices = []
            theta_step = pi / 5
            theta_start = pi / 2
            max_radius = min([self.height, self.width]) / 2
            star_center_x = self.x + max_radius
            star_center_y = self.y + max_radius
            for i in range(10):
                radius_multiplier = max_radius * (1 + ((i + 1) % 2)) / 2
                x = star_center_x + radius_multiplier * cos(theta_start + i * theta_step)
                y = star_center_y + radius_multiplier * sin(theta_start + i * theta_step)
                vertices.extend([x, y, 0, 0])
                indices.append(i)
            Color(1, 1, 0)
            # Rectangle(pos=self.pos, size=self.size)
            Mesh(vertices=vertices, indices=indices, mode="triangle_fan")
