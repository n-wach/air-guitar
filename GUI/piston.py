from kivy.uix.widget import Widget


class Piston(Widget):

    def extend(self):
        self.color = self.extended_color

    def retract(self):
        self.color = self.retracted_color
