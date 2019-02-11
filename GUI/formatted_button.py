from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.label import Label
from kivy.properties import ListProperty, BooleanProperty, ObjectProperty
from kivy.uix.button import Button
from kivy.clock import Clock
from functools import partial


class FormattedButton(ButtonBehavior, Label):

    background_color = ListProperty(None)
    current_background_color = ListProperty(None)
    disabled_color = ListProperty(None)
    down_color = ListProperty(None)

    def __init__(self, **kwargs):
        super(FormattedButton, self).__init__(**kwargs)
        self.bind(background_color=self.current_background_color.prop.set)
        self._disabled = False
        self.disabled_multipliers = [.2, .2, .2, .5]
        self.always_release = False

    @property
    def disabled(self):
        return self._disabled

    @disabled.setter
    def disabled(self, nv):
        self._disabled = nv
        self.change_background_color()

    def change_background_color(self):
        if self.disabled:
            if len(self.disabled_color) == 0:
                temp_disabled_color = []
                for color, multiplier in zip(self.background_color, self.disabled_multipliers):
                    temp_disabled_color.append(color * multiplier)
                self.current_background_color = temp_disabled_color
            else:
                self.current_background_color = self.disabled_color
        else:
            self.current_background_color = self.background_color
