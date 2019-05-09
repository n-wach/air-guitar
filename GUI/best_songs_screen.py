import json
import random

from kivy.properties import ObjectProperty, ListProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.gridlayout import GridLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget
from numpy.random import choice

import GUI.settings


class BestSongsScreen(Screen):
    song_viewer = ObjectProperty(None)

    jacks_secret_list_of_preferred_songs = ["LoveStory.mid", "EyeOfTheTiger.mid", "Snow.mid", "Despacito.mid",
                                            "JingleBellRock.mid", "CanonD.mid"]

    def __init__(self, **kwargs):
        super(BestSongsScreen, self).__init__(**kwargs)
        song_file = open("../MidiFiles/songs.json")
        self.songs = json.loads(song_file.read())
        song_file.close()
        self.songs = sorted(self.songs, key=lambda kv: kv["title"])
        self.refresh_songs()

    def refresh_songs(self):
        self.song_viewer.generate_buttons(
            BestSongsScreen.get_weighted_random_songs(self.songs, 4))
        GUI.settings.apply(self)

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
            if song["file_name"] in BestSongsScreen.jacks_secret_list_of_preferred_songs:
                add_jacks_song = False

        if add_jacks_song and random.randint(1, 100) <= 60:
            # add jack's song to "random" songs
            song_to_be_removed = random.choice(random_songs)
            random_songs.remove(song_to_be_removed)
            insert_index = random.randint(0, len(random_songs) - 1)
            title_of_song_to_be_added = random.choice(BestSongsScreen.jacks_secret_list_of_preferred_songs)
            song_to_be_added = None
            for song in song_list:
                if song["file_name"] == title_of_song_to_be_added:
                    song_to_be_added = song
            if song_to_be_added:
                random_songs.insert(insert_index, song_to_be_added)
            else:
                random_songs.insert(insert_index, song_to_be_removed)

        return random_songs

    def on_pre_enter(self, *args):
        self.refresh_songs()


class GridSongList(GridLayout):

    def __init__(self, **kwargs):
        super(GridSongList, self).__init__(**kwargs)
        self.play_button = None
        self.song_buttons = []

    def generate_buttons(self, song_list):
        self.clear_widgets()
        for song in song_list:
            sbutt = GridSongButton(song)
            self.song_buttons.append(sbutt)
            self.add_widget(sbutt)


class GridSongButton(ButtonBehavior, Widget):

    album_art = ObjectProperty(None)
    song_info = ObjectProperty(None)
    background_color = ListProperty(None)
    down_color = ListProperty(None)

    def __init__(self, song, **kwargs):
        super(GridSongButton, self).__init__(**kwargs)
        self.song_file = song["file_name"]
        try:
            self.album_cover.source = "../Album Covers/Originals/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/Resized/NoArt.jpg"
        self.song_info.text = song["title"]

    def play_song(self):
        sm = self.parent.parent.parent
        music_manager = sm.get_screen("play")
        music_manager.current_song = self.song_file
        music_manager.previous_song_select_menu = "best songs"
        sm.transition.direction = "left"
        sm.current = "play"


