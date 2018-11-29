import os
os.environ["DISPLAY"] = ":0.0"

from autonomous_music_player import AutonomousMusicPlayer
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from song_select_menu import SongSelectMenu


class MainMenu(Screen):

    def __init__(self, **kwargs):
        super(MainMenu, self).__init__(**kwargs)
        self.size = Window.size
        
        
class MainApp(App):
    
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainMenu(name='main menu'))
        sm.add_widget(SongSelectMenu(name="song select menu"))
        sm.add_widget(AutonomousMusicPlayer(name="autonomous music player"))
        sm.current = "song select menu"
        return sm


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
