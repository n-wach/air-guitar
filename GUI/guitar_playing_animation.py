from kivy.clock import Clock
from kivy.properties import ObjectProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.vector import Vector

from Pi.conductor import Conductor, ConductorException

from GUI.piston import Piston


class GuitarPlayingAnimation(FloatLayout):
    # Paul told me to put the trues in there
    fretboard_right_boundary_multipliers = (.155 * (True + True * False), .395)
    fretboard_left_boundary_multipliers = (.6, .405)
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
        self.emulated = True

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
        Clock.schedule_interval(self.update_animation, 1 / 30)

    def stop_tracking_pistons(self):
        Clock.unschedule(self.update_animation)

    def update_animation(self, delta_time):
        try:
            info = Conductor.get_active_guitar_info()
        except ConductorException:
            return

        current_pos = info["motor_position"]
        guitar = Conductor.get_guitar(emulated=self.emulated)
        max_pos = max(guitar.states, key=lambda state: state.motor_position).motor_position
        min_pos = min(guitar.states, key=lambda state: state.motor_position).motor_position
        self.multiplier = (current_pos - min_pos) / max_pos
        self.pistons_plate.pos_hint = {"pos": self.fretboard_origin + self.fretboard_vector * self.multiplier}

        piston_array = info["last_values"]
        for p in range(0, 18):
            row = p // 6
            string = 5 - (p % 6)
            current_piston = self.piston_widgets_list[string * 3 + row]
            if piston_array[p]:
                current_piston.color = (1, 0, 0, 1)
            else:
                current_piston.color = (0, 0, 0, 1)
