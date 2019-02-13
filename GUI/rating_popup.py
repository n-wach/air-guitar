import GUI

from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import ObjectProperty, NumericProperty
from kivy.graphics import Color, Mesh
from math import cos, sin, pi


class RatingPopup(ModalView):

    rating = NumericProperty(None)

    def __init__(self, **kwargs):
        super(RatingPopup, self).__init__(**kwargs)
        self.rating = -1
        self.star_buttons = []
        for i in range(5):
            butt = StarButton(rating_value=i+1, on_press=self.set_rating)
            self.rating_stars.add_widget(butt)
            self.star_buttons.append(butt)
        self.set_rating(0)

        GUI.settings.apply(self)

    def set_rating(self, rater):
        if isinstance(rater, StarButton):
            new_rating = rater.rating_value
        elif isinstance(rater, int):
            new_rating = rater
        else:
            raise TypeError

        if new_rating == self.rating:
            return
        elif new_rating == 0:
            self.rating = -1
        else:
            self.rating = new_rating

        self.deselect_stars()
        for i in range(new_rating):
            self.star_buttons[i].select()

    def deselect_stars(self):
        for star in self.star_buttons:
            star.deselect()


class StarButton(ButtonBehavior, Widget):

    current_color = ObjectProperty((1, 1, 1, 1))
    deselected_color = ObjectProperty((1, 1, 1, 1))
    selected_color = ObjectProperty((1, 1, 0, 1))
    down_color = ObjectProperty((1, 0, 0, 1))

    def __init__(self, rating_value=None, **kwargs):
        super(StarButton, self).__init__(**kwargs)

        self.rating_value = rating_value
        self.is_selected = False

        self.bind(current_color=lambda obj, nv: self.update_star())
        self.bind(pos=lambda obj, nv: self.update_star())
        self.bind(size=lambda obj, nv: self.update_star())
        self.bind(selected_color=lambda obj, nv: self.update_star())
        self.bind(deselected_color=lambda obj, nv: self.update_star())

        self.update_star()

    def update_star(self):
        self.canvas.clear()
        self.canvas.add(Color(*self.current_color))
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

    def select(self):
        self.is_selected = True
        self.current_color = self.selected_color

    def deselect(self):
        self.is_selected = False
        self.current_color = self.deselected_color

    def on_press(self):
        self.current_color = self.down_color

    def on_touch_up(self, touch):
        super(StarButton, self).on_touch_up(touch)
        if self.is_selected is True:
            self.current_color = self.selected_color
        else:
            self.current_color = self.deselected_color
