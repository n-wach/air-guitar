from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.image import Image
from kivy.properties import ListProperty


class IconButton(ButtonBehavior, Image):

    on_press_color = ListProperty([.2, .2, 1, 1])
    background_color = ListProperty([1, 1, 1, 1])

    def __init__(self, **kwargs):
        super(IconButton, self).__init__(**kwargs)
        self.color = self.background_color
        self.bind(background_color=lambda obj, nv: self.update_color())

    def update_color(self):
        self.color = self.background_color

    def on_press(self):
        self.color = self.on_press_color

    def on_touch_up(self, touch):
        super(IconButton, self).on_touch_up(touch)
        self.color = self.background_color
