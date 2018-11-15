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
from icon_button import IconButton


class AutonomousMusicPlayer(Screen):

    guitar_animation = ObjectProperty(None)
    music_manager = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AutonomousMusicPlayer, self).__init__(**kwargs)
        self.size = Window.size
        self.pause_button = IconButton(source="Images/PauseButton.png", on_press=self.toggle_pause_play)
        self.play_button = IconButton(source="Images/PlayButton.png", on_press=self.toggle_pause_play)
        self.stop_button = IconButton(source="Images/StopButton.png", on_press=self.exit)
        self.mode = "play"
        self.music_manager.add_widget(self.pause_button)
        self.music_manager.add_widget(self.stop_button)

    def on_pre_enter(self):
        self.guitar_animation.start_tracking_pistons()

    def on_leave(self):
        self.guitar_animation.stop_tracking_pistons()

    def toggle_pause_play(self, btn):
        if self.mode == "play":
            # remove then add stop button so that it stays on the right of the music_manager
            self.music_manager.remove_widget(self.stop_button)
            self.music_manager.remove_widget(self.pause_button)
            self.music_manager.add_widget(self.play_button)
            self.music_manager.add_widget(self.stop_button)
            self.mode = "pause"
        elif self.mode == "pause":
            # remove then add stop button so that it stays on the right of the music_manager
            self.music_manager.remove_widget(self.stop_button)
            self.music_manager.remove_widget(self.play_button)
            self.music_manager.add_widget(self.pause_button)
            self.music_manager.add_widget(self.stop_button)
            self.mode = "play"
        else:
            print("invalid mode: ", self.mode)

    def exit(self, btn):
        self.manager.transition.direction = "right"
        self.manager.current = "song select menu"
