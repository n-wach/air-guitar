from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import ObjectProperty, NumericProperty


class VariableHorizontalSpacingGridLayout(FloatLayout):

    spacing_function = ObjectProperty(None)
    initial_horizontal_spacing = NumericProperty(.1)
    vertical_spacing = NumericProperty(.1)
    width = NumericProperty(4)

    def __init__(self, width=4, initial_spacing=.01, spacing_function=lambda prev: prev, **kwargs):
        super().__init__(**kwargs)
        for i in range(0, width):
            b = BoxLayout(size_hint=(None, 1), orientation="vertical")
            super().add_widget(b)
        self.initial_horizontal_spacing = initial_spacing
        self.spacing_function = spacing_function

        self.bind(pos=lambda obj, nv: self.update_box_layouts_sizes_and_positions())
        self.bind(size=lambda obj, nv: self.update_box_layouts_sizes_and_positions())
        self.bind(initial_horizontal_spacing=lambda obj, nv: self.update_box_layouts_sizes_and_positions())
        self.bind(vertical_spacing=lambda obj, nv: self.update_box_layout_vertical_spacings())

        self.update_box_layouts_sizes_and_positions()
        self.update_box_layout_vertical_spacings()

    def add_widget(self, widget, index=0, canvas=None):
        min(self.children, key=lambda layout: len(layout.children)).add_widget(widget, index=index, canvas=canvas)

    def update_box_layouts_sizes_and_positions(self):
        spacings = [self.initial_horizontal_spacing]
        for i in range(0, len(self.children) - 1):
            spacings.append(self.spacing_function(spacings[-1]))
        space_for_layouts = 1
        for s in spacings:
            space_for_layouts -= s
        layout_width = space_for_layouts / len(self.children)

        right_side_of_last_layout_multiplier = self.width - self.height * .65

        # if right_side_of_last_layout_multiplier > 0:
        #     layout_width *= right_side_of_last_layout_multiplier
        #     for i in range(0, len(spacings)):
        #         spacings[i] *= right_side_of_last_layout_multiplier

        pos_tracker = 0
        for i in range(0, len(self.children)):
            self.children[i].pos_hint = {"pos": (pos_tracker, 0)}
            self.children[i].size_hint_x = layout_width
            pos_tracker += spacings[i] + layout_width
        return

    def update_box_layout_vertical_spacings(self):
        return
        for layout in self.box_layouts:
            layout.spacing = self.vertical_spacing
