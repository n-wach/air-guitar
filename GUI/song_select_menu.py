import json

from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen


class SongSelectMenu(Screen):

    play_button = ObjectProperty(None)
    song_viewer = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(SongSelectMenu, self).__init__(**kwargs)

        song_file = open("../MidiFiles/songs.json")
        self.songs = json.loads(song_file.read())
        song_file.close()
        self.mode = ""
        self.has_been_opened_before = False

    def on_pre_enter(self):
        # this is not in __init__ because none of the widgets described in song_select_menu.kv file haven't been made
        # when __init__ runs.
        if not self.has_been_opened_before:
            # allows song_viewer to enable and disable play button
            self.song_viewer.play_button = self.play_button
            self.change_mode("autonomous")
        self.song_viewer.deselect_buttons()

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
        self.song_viewer.deselect_buttons()


