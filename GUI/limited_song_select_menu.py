import json
import random
import GUI.settings

from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen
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
            with open("../MidiFiles/song_statistics.json") as song_file:
                song_statistics = json.loads(song_file.read())
        except (json.JSONDecodeError, FileNotFoundError):
                song_statistics = {}

        for song in song_list:
            try:
                stats = song_statistics[song["file_name"]]
                weight = (stats["num_plays"] + 1) * (stats["avg_rating"] + 1)
                weighted_list.extend([song["file_name"]] * weight)
            except (KeyError, TypeError):
                # TypeError will happen if avg_rating is None
                try:
                    weighted_list.append(song["file_name"])
                except KeyError:
                    pass

        random_songs = []
        while len(random_songs) < num_randoms:
            next_choice = random.choice(weighted_list)
            if next_choice not in random_songs:
                random_songs.append(next_choice)

        add_jacks_song = True
        for song in random_songs:
            if song in LimitedSongSelectMenu.jacks_secret_list_of_preferred_songs:
                add_jacks_song = False

        if add_jacks_song and random.randint(1, 100) <= 60:
            random_songs.remove(random.choice(random_songs))
            insert_index = random.randint(0, len(random_songs) - 1)
            song_to_be_added = random.choice(LimitedSongSelectMenu.jacks_secret_list_of_preferred_songs)
            random_songs.insert(insert_index, song_to_be_added)

        return [song for song in song_list for name in random_songs if song["file_name"] == name]
