import os
#os.environ["DISPLAY"] = ":0.0"
#os.environ["KIVY_WINDOW"] = "sdl2"
os.system("xrandr --size 1280x720")
os.system("xrandr -o 2")
os.system("xinput set-prop 4 --type=float 'Coordinate Transformation Matrix' -1 0 1 0 -1 1 0 0 1")
os.system("xinput set-prop 6 --type=float 'Coordinate Transformation Matrix' -1 0 1 0 -1 1 0 0 1")

from kivy.app import App
from kivy.core.window import Window
from GUI.all_song_select_menu import AllSongSelectMenu
from GUI.autonomous_music_player import AutonomousMusicPlayer
from GUI.song_list_viewer import SongListViewer, ListSongButton
from GUI.icon_button import IconButton
from GUI.piston import Piston
from GUI.guitar_playing_animation import GuitarPlayingAnimation
from GUI.limited_song_select_menu import LimitedSongSelectMenu
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder
from kivy.factory import Factory
import kivy
import GUI.settings

from Pi.conductor import Conductor

_yes_these_are_important = ListSongButton, SongListViewer, IconButton, Piston, GuitarPlayingAnimation

kivy.require("1.10.1")

# Window.fullscreen = True
# Window.size = (1280, 720)

Builder.load_file("mainj.kv")
Factory.register("VariableHorizontalSpacingGridLayout", module="GUI.variable_horizontal_spacing_grid_layout")
Factory.register("Star", module="GUI.song_list_viewer")

if not GUI.settings.WILL_EMULATE:
    Conductor.get_guitar()


class MainApp(App):

    def __init__(self, **kwargs):
        super(MainApp, self).__init__(*kwargs)
        self.sm = None

    def build(self):
        self.sm = ScreenManager()
        self.sm.add_widget(AllSongSelectMenu(name="all song select menu"))
        self.sm.add_widget(AutonomousMusicPlayer(name="autonomous music player"))
        self.sm.add_widget(LimitedSongSelectMenu(name="limited song select menu"))
        self.sm.current = "limited song select menu"
        return self.sm

    def on_stop(self):
        Conductor.stop_song()


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
