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
from kivy.uix.screenmanager import ScreenManager, ScreenManagerException
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty
import kivy

_yes_these_are_important = ListSongButton, SongListViewer, IconButton, Piston, GuitarPlayingAnimation

kivy.require("1.10.1")

#Window.fullscreen = True
#Window.size = (1280, 720)

Builder.load_file("mainj.kv")


class MainApp(App):

    def __init__(self, **kwargs):
        super(MainApp, self).__init__(*kwargs)
        self.sm = None

    def build(self):
        self.sm = ScreenManager()
        self.sm.add_widget(AllSongSelectMenu(name="all song select menu"))
        self.sm.add_widget(AutonomousMusicPlayer(name="autonomous music player"))
        self.sm.add_widget(LoadingScreen(name="loading screen"))
        self.sm.add_widget(LimitedSongSelectMenu(name="limited song select menu"))
        self.sm.current = "autonomous music player"
        return self.sm

    def on_stop(self):
        try:
            music_player = self.sm.get_screen("autonomous music player")
        except ScreenManagerException:
            return
        if music_player.s:
            music_player.s.stop = True
            music_player.guitar.arduino.serial.status = 0


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
