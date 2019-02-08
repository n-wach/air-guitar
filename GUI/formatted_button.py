from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.label import Label
from kivy.clock import Clock
from functools import partial


class FormattedButton(ButtonBehavior, Label):

    def __init__(self, **kwargs):
        super(FormattedButton, self).__init__(**kwargs)
        self.bind(background_color=self.current_background_color.setter)

        def foo(obj, dt):
            obj.background_color = 0, 0, 0, 1
        Clock.schedule_once(partial(foo, self))
