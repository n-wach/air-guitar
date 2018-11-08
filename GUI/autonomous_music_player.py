from kivy.app import App
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.properties import NumericProperty, ObjectProperty
from kivy.uix.label import Label
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from guitar_playing_animation import GuitarPlayingAnimation


class AutonomousMusicPlayer(Screen):
    
    song_select_menu_button = ObjectProperty(None)
    guitar_animation = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super(AutonomousMusicPlayer, self).__init__(**kwargs)
        self.size = Window.size

    def on_enter(self):
        self.guitar_animation.start_tracking_pistons()

    def on_leave(self):
        self.guitar_animation.stop_tracking_pistons()
