import json
import random

import GUI.settings

from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from numpy.random import choice

from GUI.song_grid_viewer import SongGridViewer


class LimitedSongSelectMenu(Screen):
    song_viewer = ObjectProperty(None)

    jacks_secret_list_of_preferred_songs = ["LoveStory.mid", "EyeOfTheTiger.mid", "Snow.mid", "Despacito.mid",
                                            "JingleBellRock.mid", "CanonD.mid"]

    def __init__(self, **kwargs):
        super(LimitedSongSelectMenu, self).__init__(**kwargs)
        song_file = open("../MidiFiles/songs.json")
        self.songs = json.loads(song_file.read())
        song_file.close()
        self.songs = sorted(self.songs, key=lambda kv: kv["title"])

        self.mode = ""
        self.change_mode("autonomous")
        GUI.settings.apply(self)

    def change_mode(self, mode):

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

        self.song_viewer.generate_buttons(
            LimitedSongSelectMenu.get_weighted_random_songs(songs_to_maybe_be_displayed, 4))
        GUI.settings.apply(self)

    def on_pre_enter(self):
        self.change_mode("autonomous")

    @staticmethod
    def get_weighted_random_songs(song_list, num_randoms):
        try:
            with open("../MidiFiles/song_statistics.json") as song_file:
                song_statistics = json.loads(song_file.read())
        except (json.JSONDecodeError, FileNotFoundError):
            song_statistics = {}

        weight_list = []
        for song in song_list:
            try:
                stats = song_statistics[song["file_name"]]
                weight = (stats["num_plays"] + 1) * (stats["avg_rating"] + 1)
                weight_list.append(weight)
            except (KeyError, TypeError):
                # TypeError will happen if avg_rating is None
                weight_list.append(1)

        weight_sum = 0
        for w in weight_list:
            weight_sum += w
        weight_list = [w / weight_sum for w in weight_list]

        random_songs = choice(song_list, 4, p=weight_list, replace=False).tolist()

        add_jacks_song = True
        for song in random_songs:
            if song["file_name"] in LimitedSongSelectMenu.jacks_secret_list_of_preferred_songs:
                add_jacks_song = False

        if add_jacks_song and random.randint(1, 100) <= 60:
            # add jack's song to "random" songs
            song_to_be_removed = random.choice(random_songs)
            random_songs.remove(song_to_be_removed)
            insert_index = random.randint(0, len(random_songs) - 1)
            title_of_song_to_be_added = random.choice(LimitedSongSelectMenu.jacks_secret_list_of_preferred_songs)
            song_to_be_added = None
            for song in song_list:
                if song["file_name"] == title_of_song_to_be_added:
                    song_to_be_added = song
            if song_to_be_added:
                random_songs.insert(insert_index, song_to_be_added)
            else:
                random_songs.insert(insert_index, song_to_be_removed)

        return random_songs
