from math import pi, cos, sin

from kivy.graphics.context_instructions import Color
from kivy.graphics.vertex_instructions import Mesh
from kivy.properties import ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import ListProperty
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

import json

with open("../MidiFiles/song_statistics.json") as file:
    song_statistics = json.load(file)


class SongListViewer(ScrollView):

    song_grid = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(SongListViewer, self).__init__(**kwargs)
        self.play_button = None
        self.song_buttons = []

    def generate_buttons(self, song_list):
        self.song_grid.clear_widgets()

        for song in song_list:
            sbutt = ListSongButton(song, on_release=self.select_song)
            self.song_buttons.append(sbutt)
            self.song_grid.add_widget(sbutt)

    def select_song(self, song_button):

        song_is_selected = song_button.is_selected
        self.deselect_buttons()
        if not song_is_selected:
            song_button.select()
            self.play_button.disabled = False

    def deselect_buttons(self, keep_play_button_enabled=False):
        for b in self.song_buttons:
            b.deselect()
        if not keep_play_button_enabled:
            self.play_button.disabled = True

    def update_ratings(self):
        with open("../MidiFiles/song_statistics.json") as file:
            song_statistics = json.load(file)
        for butt in self.song_buttons:
            try:
                r = song_statistics[butt.song_file]["avg_rating"]
                if isinstance(r, (int, float)):
                    butt.set_rating(int(r + .5))
                else:
                    butt.set_rating(0)
            except KeyError:
                butt.set_rating(0)


class ListSongButton(ButtonBehavior, Widget):

    album_art = ObjectProperty(None)
    song_info = ObjectProperty(None)
    rating_stars = ObjectProperty(None)

    on_press_color = ListProperty([.2, .2, 1, 1])
    background_color = ListProperty([1, 1, 1, 1])

    def __init__(self, song, **kwargs):
        self._on_press_from_kwargs = kwargs.pop("on_press", None)
        super(ListSongButton, self).__init__(**kwargs)
        self.song_file = song["file_name"]
        try:
            self.album_cover.source = "../Album Covers/Originals/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/Resized/NoArt.jpg"

        self.song_info.text = song["title"]
        self.is_selected = False
        self.deselected_color = (1, 1, 1, 1)
        self.selected_color = (1, 0, 0, 1)
        self.background_color = self.deselected_color
        self.current_background_color = self.background_color
        try:
            r = song_statistics[song["file_name"]]["avg_rating"]
            if isinstance(r, (int, float)):
                self.set_rating(int(r + .5))
            else:
                self.set_rating(0)
        except KeyError:
            self.set_rating(0)
        self.bind(background_color=lambda obj, nv: self.update_color())

    def select(self):
        self.is_selected = True
        music_manager = self.parent.parent.parent.parent.get_screen("autonomous music player")
        music_manager.current_song = self.song_file
        music_manager.previous_song_select_menu = "all song select menu"
        self.background_color = self.selected_color

    def deselect(self):
        self.is_selected = False
        self.background_color = self.deselected_color

    def update_color(self):
        self.current_background_color = self.background_color

    def on_press(self):
        self.current_background_color = self.on_press_color
        if callable(self._on_press_from_kwargs):
            self._on_press_from_kwargs()

    def on_touch_up(self, touch):
        super(ListSongButton, self).on_touch_up(touch)
        self.current_background_color = self.background_color

    def set_rating(self, rating):
        if self.song_info.text == "All Star":
            print("a")
            pass
        if not isinstance(rating, int):
            raise TypeError("tried to set rating of " + str(self) + " to " + rating + " of type " + type(rating))
        if rating not in range(0, 6):
            raise ValueError("tried to set rating of " + str(self) + " to " + rating +
                             "which is not an int between 0 and 5")
        for star in self.rating_stars.children:
            if star.rating_value <= rating:
                star.select()
            else:
                star.deselect()


class Star(Widget):

    current_color = ObjectProperty((0, 1, 1, 1))
    deselected_color = ObjectProperty((0, 0, 0, 1))
    selected_color = ObjectProperty((0, 1, 1, 1))

    def __init__(self, rating_value=None, **kwargs):
        super(Star, self).__init__(**kwargs)

        self.update_star()

        self.rating_value = rating_value

        self.is_selected = False

        self.bind(pos=lambda obj, nv: self.update_star())
        self.bind(size=lambda obj, nv: self.update_star())
        self.bind(current_color=lambda obj, nv: self.update_star())

        self.deselect()

    def update_star(self):
        self.canvas.clear()
        self.canvas.add(Color(*self.current_color))
        self.canvas.add(self.build_star())

    def build_star(self):
        vertices = [self.center_x, self.center_y, 0, 0]
        indices = [0]
        theta_step = pi / 5
        theta_start = pi / 2
        max_radius = min([self.height, self.width]) / 2
        for i in range(10):
            radius_multiplier = max_radius * (1 + ((i + 1) % 2)) / 2
            x = self.center_x + radius_multiplier * cos(theta_start + i * theta_step)
            y = self.center_y + radius_multiplier * sin(theta_start + i * theta_step)
            vertices.extend([x, y, 0, 0])
            indices.append(i + 1)
        indices.append(1)

        # self.canvas.clear()
        # self.canvas.add(Mesh(vertices=vertices, indices=indices, mode="triangle_fan"))

        return Mesh(vertices=vertices, indices=indices, mode="triangle_fan")

    def select(self):
        self.is_selected = True
        self.current_color = self.selected_color

    def deselect(self):
        self.is_selected = False
        self.current_color = self.deselected_color

