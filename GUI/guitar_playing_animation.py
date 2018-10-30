from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.properties import NumericProperty, ObjectProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.animation import Animation


class GuitarPlayingAnimation(FloatLayout):

    pistons = ObjectProperty(None)
    move_button = ObjectProperty(None)
    piston_movement_animations = {}

    def __init__(self, **kwargs):
        super(GuitarPlayingAnimation, self).__init__(**kwargs)
        self.generate_animations()


    def generate_animations(self):

        # Dictionary of fret x multipliers, fret 1 is the fret closest to the headstock of the guitar.
        x_muls = {1:0.5, 2:0.6}

        for fret_number in x_muls:
            self.piston_movement_animations[fret_number] = Animation(x=(self.x + self.width * x_muls[fret_number]), y=self.)

    def move_pistons(self, fret_number):
        a = Animation(x=100, y=100)
        a.start(self.pistons)

