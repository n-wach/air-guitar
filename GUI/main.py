import os
#os.environ["DISPLAY"] = ":0.0"
#os.environ["KIVY_WINDOW"] = "pygame"
#os.system("xrandr --size 1280x720")

from kivy.app import App
from kivy.core.window import Window
from GUI.song_select_menu import SongSelectMenu
from GUI.autonomous_music_player import AutonomousMusicPlayer
from GUI.song_viewer import SongViewer, SongButton
from GUI.icon_button import IconButton
from GUI.piston import Piston
from GUI.guitar_playing_animation import GuitarPlayingAnimation
from GUI.loading_screen import LoadingScreen
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder
import kivy

_yes_these_are_important = SongButton, SongViewer, IconButton, Piston, GuitarPlayingAnimation

kivy.require("1.10.1")

#Window.fullscreen = True
#Window.size = (1280, 720)

Builder.load_file("mainj.kv")


class MainApp(App):
    
    def build(self):
        sm = ScreenManager()
        sm.add_widget(SongSelectMenu(name="song select menu"))
        sm.add_widget(AutonomousMusicPlayer(name="autonomous music player"))
        sm.add_widget(LoadingScreen(name="loading screen"))
        sm.current = "song select menu"
        return sm


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
