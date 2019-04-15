from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import ObjectProperty, NumericProperty


class VariableHorizontalSpacingGridLayout(FloatLayout):

    spacing_function = ObjectProperty(None)
    initial_horizontal_spacing = NumericProperty(None)
    vertical_spacing = NumericProperty(None)
    width = NumericProperty(None)

    def __init__(self, width=4, initial_spacing=.01, spacing_function=lambda prev: prev, **kwargs):
        super().__init__(**kwargs)
        self.box_layouts = []
        for i in range(0, width):
            b = BoxLayout(size_hint = (None, 1), orientation="vertical")
            self.box_layouts.append(b)
            super().add_widget(b)
        self.initial_horizontal_spacing = initial_spacing
        self.spacing_function = spacing_function

        self.bind(pos=lambda obj, nv: self.update_box_layouts_sizes_and_positions())
        self.bind(size=lambda obj, nv: self.update_box_layouts_sizes_and_positions())
        self.bind(initial_horizontal_spacing=lambda obj, nv: self.update_box_layouts_sizes_and_positions())
        self.bind(vertical_spacing=lambda obj, nv: self.update_box_layout_vertical_spacings())

    def add_widget(self, widget, index=0, canvas=None):
        prev_layout_len = 1
        for layout in self.box_layouts:
            if len(layout.children) < prev_layout_len:
                layout.add_widget(widget, index=index, canvas=canvas)
                break
            else:
                prev_layout_len = len(layout.children)

    def update_box_layouts_sizes_and_positions(self):
        spacings = [self.initial_horizontal_spacing]
        for i in range(0, len(self.box_layouts) - 1):
            spacings.append(self.spacing_function(spacings[-1]))
        return

    def update_box_layout_vertical_spacings(self):
        for layout in self.box_layouts:
            layout.spacing = self.vertical_spacing
