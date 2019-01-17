import os
#os.environ["DISPLAY"] = ":0.0"
#os.environ["KIVY_WINDOW"] = "pygame"
#os.system("xrandr --size 1280x720")

from kivy.app import App
from kivy.core.window import Window
from GUI.all_song_select_menu import AllSongSelectMenu
from GUI.autonomous_music_player import AutonomousMusicPlayer
from GUI.song_list_viewer import SongListViewer, ListSongButton
from GUI.icon_button import IconButton
from GUI.piston import Piston
from GUI.guitar_playing_animation import GuitarPlayingAnimation
from GUI.limited_song_select_menu import LimitedSongSelectMenu
from GUI.loading_screen import LoadingScreen
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty
import kivy

_yes_these_are_important = ListSongButton, SongListViewer, IconButton, Piston, GuitarPlayingAnimation

kivy.require("1.10.1")

#Window.fullscreen = True
#Window.size = (1280, 720)

Builder.load_file("mainj.kv")


class ScreenManagerWithHistory(ScreenManager):

    def __init__(self, **kwargs):
        super(ScreenManagerWithHistory, self).__init__(**kwargs)
        self.screen_history = []
        self.bind(current=self.update_screen_history)

    def update_screen_history(self, screen_object, new_value):
        self.screen_history.append(new_value)


class MainApp(App):
    
    def build(self):
        sm = ScreenManagerWithHistory()
        sm.add_widget(AllSongSelectMenu(name="all song select menu"))
        sm.add_widget(AutonomousMusicPlayer(name="autonomous music player"))
        sm.add_widget(LoadingScreen(name="loading screen"))
        sm.add_widget(LimitedSongSelectMenu(name="limited song select menu"))
        sm.current = "limited song select menu"
        return sm


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
