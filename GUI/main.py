import os

from kivy.cache import Cache

from GUI.admin_screen import AdminScreen
from GUI.pass_code_screen import PassCodeScreen

os.environ["KIVY_WINDOW"] = "egl_rpi"

from kivy.app import App
from GUI.all_songs_screen import AllSongsScreen, ListSongButton
from GUI.play_screen import PlayScreen, Piston, GuitarPlayingAnimation
from GUI.icon_button import IconButton
from GUI.formatted_button import FormattedButton
from GUI.best_songs_screen import BestSongsScreen
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder
from kivy.factory import Factory
import kivy
import GUI.settings

from Pi.conductor import Conductor

_yes_these_are_important = ListSongButton, IconButton, Piston, GuitarPlayingAnimation, FormattedButton

kivy.require("1.10.1")

Builder.load_file("main_k.kv")
Factory.register("VariableHorizontalSpacingGridLayout", module="GUI.variable_horizontal_spacing_grid_layout")
Factory.register("Star", module="GUI.all_songs_screen")
Factory.register("StarButton", module="GUI.play_screen")

Conductor.get_guitar(emulated=GUI.settings.WILL_EMULATE)


class MainApp(App):

    def __init__(self, **kwargs):
        super(MainApp, self).__init__(**kwargs)
        self.sm = None
        self.last_screen = "best songs"

    def build(self):
        self.sm = ScreenManager()
        self.sm.add_widget(AdminScreen(name="admin"))
        self.sm.add_widget(PassCodeScreen(name="passcode"))
        self.sm.add_widget(PlayScreen(name="play"))
        self.sm.add_widget(AllSongsScreen(name="all songs"))
        self.sm.add_widget(BestSongsScreen(name="best songs"))
        self.sm.current = "best songs"
        return self.sm

    def on_stop(self):
        Conductor.stop_song()

    def play_song(self, song):
        self.last_screen = self.sm.current
        self.sm.get_screen("play").current_song = song
        self.sm.transition.direction = "left"
        self.sm.current = "play"

    def stop_playing_song(self):
        Conductor.stop_song()
        Cache.remove("kv.image")
        Cache.remove("kv.texture")
        if self.sm.current == "play":
            self.sm.transition.direction = "right"
            self.sm.current = self.last_screen


if __name__ == "__main__":
    main_app = MainApp()
    main_app.run()
