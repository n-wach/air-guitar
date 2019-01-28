from kivy.clock import Clock
from kivy.uix.screenmanager import Screen

import Pi.conductor
import Pi.hardware


class LoadingScreen(Screen):
    def on_enter(self):
        music_player = self.manager.get_screen("autonomous music player")
        if music_player.s:
            music_player.s.stop = True
            music_player.guitar.arduino.serial.status = 0
        try:
            music_player.s = Pi.conductor.Song({"file_name": music_player.current_song}, music_player.guitar)
        except FileNotFoundError:
            print("File not found")
        music_player.s.path()

        Clock.schedule_once(lambda dt: self.change_screen())

    def change_screen(self):
        self.manager.current = "autonomous music player"
