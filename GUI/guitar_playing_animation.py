from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.properties import NumericProperty, ObjectProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock
from kivy.vector import Vector
from kivy.uix.label import Label
from kivy.animation import Animation


class GuitarPlayingAnimation(FloatLayout):
    fretboard_left_boundary_multipliers = (.335, .407)
    fretboard_right_boundary_multipliers = (.685, .395)
    pistons = ObjectProperty(None)
    move_button = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(GuitarPlayingAnimation, self).__init__(**kwargs)
        self.fretboard_origin = Vector(0, 0)
        self.fretboard_vector = Vector(0, 0)
        self.multiplier = 0

    def start_tracking_pistons(self):
        Clock.schedule_interval(self.move_pistons_image_to_match_hardware, 0.01)

        self.fretboard_origin = Vector(self.fretboard_left_boundary_multipliers)
        fretboard_terminal_point = Vector(self.fretboard_right_boundary_multipliers)
        self.fretboard_vector = fretboard_terminal_point - self.fretboard_origin

        self.pistons.pos_hint = {"pos": self.fretboard_origin}
        self.multiplier = 0

    def stop_tracking_pistons(self):
        Clock.unschedule(self.move_pistons_image_to_match_hardware)

    def move_pistons_image_to_match_hardware(self, delta_time):
        self.pistons.pos_hint = {"pos": self.fretboard_origin + self.fretboard_vector * self.multiplier}
        self.multiplier += 0.001
