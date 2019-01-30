import json
import random

from kivy.clock import Clock
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen
from GUI.song_grid_viewer import SongGridViewer

import Pi.conductor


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
        songs_to_maybe_be_displayed = []

        if mode == "autonomous":
            for song in self.songs:
                try:
                    if song["is_autonomous"]:
                        songs_to_maybe_be_displayed.append(song)
                except KeyError:
                    pass
        elif mode == "strum":
            for song in self.songs:
                try:
                    if song["is_strum"]:
                        songs_to_maybe_be_displayed.append(song)
                except KeyError:
                    pass

        self.song_viewer.generate_buttons(LimitedSongSelectMenu.get_weighted_random_songs(songs_to_maybe_be_displayed, 4))

    @staticmethod
    def get_weighted_random_songs(song_list, num_randoms):
        weighted_list = []
        try:
            with open("../MidiFiles/song_statistics") as song_file:
                song_statistics = json.loads(song_file.read())
        except (json.JSONDecodeError, FileNotFoundError):
                song_statistics = {}

        for song in song_list:
            try:
                # right now this will always raise a keyerror because filenames in song statistics are actually relative paths
                weighted_list.extend([song["file_name"]] * song_statistics[song["filename"]]["avg_rating"])
            except (KeyError, TypeError):
                # TypeError will happen if avg_rating is None
                weighted_list.append(song["file_name"])

        weighted_list.extend(["Megalovania.mid"] * 100)

        random_songs = []
        while len(random_songs) < num_randoms:
            next_choice = random.choice(weighted_list)
            if next_choice not in random_songs:
                random_songs.append(next_choice)

        return [song for song in song_list for name in random_songs if song["file_name"] == name]
