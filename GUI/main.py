import os
os.environ["DISPLAY"] = ":0.0"

from kivy.app import App
from kivy.core.window import Window
from song_select_menu import SongSelectMenu
from autonomous_music_player import AutonomousMusicPlayer
from kivy.uix.screenmanager import ScreenManager, Screen
from guitar_playing_animation import GuitarPlayingAnimation
from icon_button import IconButton
from piston import Piston
from song_viewer import SongViewer
from kivy.lang import Builder
import kivy

kivy.require("1.10.1")

#Window.fullscreen = True
#Window.size = (1280, 720)

Builder.load_file("mainj.kv")


class MainApp(App):
    
    def build(self):
        sm = ScreenManager()
        sm.add_widget(SongSelectMenu(name="song select menu"))
        sm.add_widget(AutonomousMusicPlayer(name="autonomous music player"))
        sm.add_widget(Screen(name="loading screen"))
        sm.current = "song select menu"
        return sm


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
