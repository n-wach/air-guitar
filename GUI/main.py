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



class MainMenu(Screen):
    song_select_menu_button = ObjectProperty(None)
        
    def __init__(self, **kwargs):
        super(MainMenu, self).__init__(**kwargs)
        self.size = Window.size
        self.song_select_menu_button.id = "go to song select menu"
        self.song_select_menu_button.bind(on_release=guitar_menus.change_screens)
        
        
class MainApp(App):
    
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainMenu(name='main menu'))
        sm.add_widget(SongSelectMenu(self.change_screens, name="song select menu"))
        return sm
    
    def change_screens(self, button):
        pass

if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
