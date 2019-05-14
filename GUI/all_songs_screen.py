import json
from math import pi, cos, sin

from kivy.app import App
from kivy.cache import Cache
from kivy.clock import Clock
from kivy.graphics.context_instructions import Color
from kivy.graphics.vertex_instructions import Mesh
from kivy.properties import ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget

import GUI.settings


class AllSongsScreen(Screen):
    song_list = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AllSongsScreen, self).__init__(**kwargs)
        self.return_scheduler = None
        Clock.schedule_once(self.populate_songs)

    def populate_songs(self, *args):
        self.song_list.children[0].clear_widgets()
        for song in GUI.settings.songs:
            sbutt = ListSongButton(song)
            self.song_list.children[0].add_widget(sbutt)
        GUI.settings.apply(self)

    def on_pre_enter(self):
        Cache.remove("kivy.image")
        self.return_scheduler = Clock.schedule_once(self.timeout, 60)

    def on_enter(self):
        self.update_ratings()

    def on_touch_down(self, touch):
        super(AllSongsScreen, self).on_touch_down(touch)
        Clock.unschedule(self.return_scheduler)
        self.return_scheduler = Clock.schedule_once(self.timeout, 60)

    def on_leave(self, *args):
        Clock.unschedule(self.return_scheduler)

    def timeout(self, *args):
        self.manager.transition.direction = "right"
        self.manager.current = "best songs"

    def back(self):
        app = App.get_running_app()
        if app.sm == "all songs":
            app.sm.transition.direction = "right"
            app.sm.current = "best songs"

    def update_ratings(self):
        with open("../MidiFiles/song_statistics.json") as file:
            song_statistics = json.load(file)
        for butt in self.song_list.children[0].children:
            try:
                r = song_statistics[butt.song["file_name"]]["avg_rating"]
                if isinstance(r, (int, float)):
                    butt.set_rating(int(r + .5))
                else:
                    butt.set_rating(0)
            except KeyError:
                butt.set_rating(0)


with open("../MidiFiles/song_statistics.json") as file:
    song_statistics = json.load(file)


class ListSongButton(ButtonBehavior, Widget):
    album_art = ObjectProperty(None)
    song_info = ObjectProperty(None)
    rating_stars = ObjectProperty(None)

    def __init__(self, song, **kwargs):
        super(ListSongButton, self).__init__(**kwargs)
        self.song = song
        self.song_file = song["file_name"]
        try:
            self.album_cover.source = "../Album Covers/MegaResized/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/MegaResized/NoArt.jpg"

        self.song_info.text = song["title"]
        self.selected_color = (.2, .2, 1, 1)
        self.default_color = ()
        try:
            r = song_statistics[song["file_name"]]["avg_rating"]
            if isinstance(r, (int, float)):
                self.set_rating(int(r + .5))
            else:
                self.set_rating(0)
        except KeyError:
            self.set_rating(0)

    def on_release(self):
        App.get_running_app().play_song(self.song)

    def set_rating(self, rating):
        if self.song_info.text == "A Cruel Angel's Thesis":
            print("a")
        if not isinstance(rating, int):
            raise TypeError("tried to set rating of " + str(self) + " to " + str(rating) + " of type " + type(rating))
        if rating < 0 or rating > 6:
            raise ValueError("tried to set rating of " + str(self) + " to " + str(rating) +
                             "which is not an int between 0 and 5")
        self.rating_stars.text = "[color=ffff00]" + ("*" * rating) + "[/color]" + \
                                 "[color=aaaaaa]" + ("*" * (5 - rating)) + "[/color]"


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
        return Mesh(vertices=vertices, indices=indices, mode="triangle_fan")

    def select(self):
        self.is_selected = True
        self.current_color = self.selected_color

    def deselect(self):
        self.is_selected = False
        self.current_color = self.deselected_color
