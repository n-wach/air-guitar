from kivy.uix.widget import Widget
from kivy.uix.button import ButtonBehavior
from kivy.properties import StringProperty
from kivy.graphics import Color, Rectangle, Ellipse


class PausePlayButton(ButtonBehavior, Widget):

    visible_button = StringProperty("play")

    def __init__(self, **kwargs):
        super(PausePlayButton, self).__init__(**kwargs)
        self.bind(visible_button=lambda obj, nv: self.update_button())
        #self.bind(current_color=lambda obj, nv: self.update_button())
        self.bind(pos=lambda obj, nv: self.update_button())
        self.bind(size=lambda obj, nv: self.update_button())
        #self.bind(selected_color=lambda obj, nv: self.update_button())
        #self.bind(deselected_color=lambda obj, nv: self.update_button())

    def generate_play_button(self):
        return Rectangle(pos=self.pos, size=self.size)

    def generate_pause_button(self):
        return Ellipse(pos=self.pos, size=self.size)

    def update_button(self):
        return
        self.canvas.clear()

        if self.visible_button == "pause":
            self.canvas.add(self.generate_play_button())
        elif self.visible_button == "play":
            self.canvas.add(self.generate_pause_button())
        else:
            raise InvalidButtonException()

        self.canvas.draw()

    def toggle(self):
        return
        if self.visible_button == "play":
            self.visible_button = "pause"
        elif self.visible_button == "pause":
            self.visible_button = "play"

    def on_press(self):
        self.toggle()


class InvalidButtonException(Exception):
    pass
