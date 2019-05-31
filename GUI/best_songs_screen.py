from kivy.app import App
from kivy.cache import Cache
from kivy.properties import ObjectProperty, ListProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget

import GUI.settings


class BestSongsScreen(Screen):
    song_grid = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(BestSongsScreen, self).__init__(**kwargs)
        self.songs = GUI.settings.songs
        self.refresh_songs()

    def refresh_songs(self):
        Cache.remove("kivy.image")
        self.song_grid.clear_widgets()
        song_list = GUI.settings.get_weighted_random_songs(self.songs, 4)
        for song in song_list:
            sbutt = GridSongButton(song)
            self.song_grid.add_widget(sbutt)
        GUI.settings.apply(self)

    def on_pre_enter(self, *args):
        self.refresh_songs()

    def admin_action(self):
        App.get_running_app().sm.current = "passcode"


class GridSongButton(ButtonBehavior, Widget):
    album_art = ObjectProperty(None)
    song_info = ObjectProperty(None)
    background_color = ListProperty(None)
    down_color = ListProperty(None)

    def __init__(self, song, **kwargs):
        super(GridSongButton, self).__init__(**kwargs)
        self.song = song
        self.song_file = song["file_name"]
        try:
            self.album_cover.source = "../Album Covers/Originals/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/Resized/NoArt.jpg"
        self.song_info.text = song["title"]

    def play_song(self):
        App.get_running_app().play_song(self.song)


