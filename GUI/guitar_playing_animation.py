from kivy.properties import ObjectProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock
from kivy.vector import Vector
from kivy.graphics import Color, Ellipse
from piston import Piston


class GuitarPlayingAnimation(FloatLayout):
    # Paul told me to put the trues in there
    fretboard_left_boundary_multipliers = (.32, .407)
    fretboard_right_boundary_multipliers = (.72, .395)
    pistons_plate = ObjectProperty(None)
    pistons = ObjectProperty(None)
    move_button = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(GuitarPlayingAnimation, self).__init__(**kwargs)
        self.fretboard_origin = Vector(0, 0)
        self.fretboard_vector = Vector(0, 0)
        self.piston_widgets_list = []
        self.multiplier = 0
        self.has_been_opened_before = False

        for i in range(0, 18):
            self.piston_widgets_list.append(Piston())

    def start_tracking_pistons(self):
        self.fretboard_origin = Vector(self.fretboard_left_boundary_multipliers)
        fretboard_terminal_point = Vector(self.fretboard_right_boundary_multipliers)
        self.fretboard_vector = fretboard_terminal_point - self.fretboard_origin

        self.pistons_plate.pos_hint = {"pos": self.fretboard_origin}

        # add pistons to pistons_plate
        if not self.has_been_opened_before:
            for piston in self.piston_widgets_list:
                self.pistons.add_widget(piston)
            self.has_been_opened_before = True

        self.multiplier = 0
        Clock.schedule_interval(self.move_piston_plate_image_to_match_hardware, 0.01)
        Clock.schedule_interval(self.update_pistons, 0.01)

    def stop_tracking_pistons(self):
        Clock.unschedule(self.move_piston_plate_image_to_match_hardware)
        Clock.unschedule(self.update_pistons)

    def move_piston_plate_image_to_match_hardware(self, delta_time):
        self.pistons_plate.pos_hint = {"pos": self.fretboard_origin + self.fretboard_vector * self.multiplier}
        if self.multiplier < 1:
            self.multiplier += 0.002

    def update_pistons(self, delta_time):
        if delta_time > 0.009:
            piston_array = [1, 1, 0,
                            0, 0, 0,
                            0, 0, 0,
                            0, 0, 0,
                            0, 0, 0,
                            0, 0, 0]
        else:
            piston_array = [1, 1, 1,
                            0, 0, 0,
                            0, 0, 0,
                            0, 0, 0,
                            0, 0, 0,
                            0, 0, 0]

        for p in range(0, len(piston_array)):
            current_piston = self.piston_widgets_list[p]
            if piston_array[p]:
                current_piston.color = (1, 0, 0, 1)
            else:
                current_piston.color = (0, 0, 0, 1)
