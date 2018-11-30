import os
os.environ["DISPLAY"] = ":0.0"

from kivy.app import App
from song_select_menu import SongSelectMenu
from autonomous_music_player import AutonomousMusicPlayer
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder


class MainApp(App):
    
    def build(self):
        sm = ScreenManager()
        Builder.load_file("song_select_menu.kv")
        sm.add_widget(SongSelectMenu(name="song select menu"))
        Builder.load_file("autonomous_music_player.kv")
        sm.add_widget(AutonomousMusicPlayer(name="autonomous music player"))
        sm.current = "autonomous music player"
        return sm


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
