import json

from kivy.clock import Clock
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen
from GUI.song_grid_viewer import SongGridViewer

import Pi.Conductor


class LimitedSongSelectMenu(Screen):

    song_viewer = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(LimitedSongSelectMenu, self).__init__(**kwargs)
        song_file = open("../MidiFiles/songs.json")
        self.songs = json.loads(song_file.read())
        song_file.close()
        self.songs = sorted(self.songs, key=lambda kv: kv["title"])

        self.mode = ""
        self.change_mode("autonomous")

    def change_mode(self, mode):
        if mode == self.mode:
            return

        self.mode = mode
        songs_to_be_displayed = []

        if mode == "autonomous":
            for song in self.songs:
                try:
                    if song["is_autonomous"]:
                        songs_to_be_displayed.append(song)
                except KeyError:
                    pass
        elif mode == "strum":
            for song in self.songs:
                try:
                    if song["is_strum"]:
                        songs_to_be_displayed.append(song)
                except KeyError:
                    pass

        self.song_viewer.generate_buttons(songs_to_be_displayed)
