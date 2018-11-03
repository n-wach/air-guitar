from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.properties import NumericProperty, ObjectProperty
from kivy.uix.label import Label
from kivy.core.window import Window
import os
import json
from song_select_menu import SongSelectMenu, SongButton, SelectableButton
from autonomous_music_player import AutonomousMusicPlayer
from kivy.uix.screenmanager import ScreenManager, Screen
from guitar_playing_animation import GuitarPlayingAnimation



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
        sm.current = "autonomous music player"
        return sm
        #return GuitarPlayingAnimation()


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
