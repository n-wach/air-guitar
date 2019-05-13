from kivy.app import App
from kivy.cache import Cache
from kivy.clock import Clock
from kivy.properties import ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget

import GUI.settings


class AllSongsScreen(Screen):
    song_list = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AllSongsScreen, self).__init__(**kwargs)
        self.return_scheduler = None
        Clock.schedule_once(self.populate_songs)

    def populate_songs(self, *args):
        self.song_list.children[0].clear_widgets()
        for song in GUI.settings.songs:
            sbutt = ListSongButton(song)
            self.song_list.children[0].add_widget(sbutt)
        GUI.settings.apply(self)

    def on_pre_enter(self):
        Cache.remove("kivy.image")
        self.return_scheduler = Clock.schedule_once(self.timeout, 60)

    def on_touch_down(self, touch):
        super(AllSongsScreen, self).on_touch_down(touch)
        Clock.unschedule(self.return_scheduler)
        self.return_scheduler = Clock.schedule_once(self.timeout, 60)

    def on_leave(self, *args):
        Clock.unschedule(self.return_scheduler)

    def timeout(self, *args):
        self.manager.transition.direction = "right"
        self.manager.current = "best songs"

    def back(self):
        app = App.get_running_app()
        if app.sm == "all songs":
            app.sm.transition.direction = "right"
            app.sm.current = "best songs"


class ListSongButton(ButtonBehavior, Widget):
    album_art = ObjectProperty(None)
    song_info = ObjectProperty(None)

    def __init__(self, song, **kwargs):
        super(ListSongButton, self).__init__(**kwargs)
        self.song = song
        self.song_file = song["file_name"]
        try:
            self.album_cover.source = "../Album Covers/Originals/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/Resized/NoArt.jpg"

        self.song_info.text = song["title"]
        self.selected_color = (.2, .2, 1, 1)
        self.default_color = ()

    def on_release(self):
        App.get_running_app().play_song(self.song)

