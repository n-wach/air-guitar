from kivy.clock import Clock
from kivy.properties import ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

import GUI.settings


class AllSongsScreen(Screen):
    play_button = ObjectProperty(None)
    song_viewer = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AllSongsScreen, self).__init__(**kwargs)
        self.song_viewer.play_button = self.play_button
        self.return_scheduler = None
        GUI.settings.apply(self)

    def on_pre_enter(self):
        self.song_viewer.select_song(None)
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


class ScrollableSongList(ScrollView):

    song_grid = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(ScrollableSongList, self).__init__(**kwargs)
        self.play_button = None
        self.selected_song = None
        self.song_buttons = []
        Clock.schedule_once(self.populate_songs)

    def populate_songs(self, *args):
        for song in GUI.settings.songs:
            sbutt = ListSongButton(song, on_press=self.select_song)
            self.song_buttons.append(sbutt)
            self.song_grid.add_widget(sbutt)

    def select_song(self, song_button):
        self.selected_song = None
        for b in self.song_buttons:
            if b is song_button:
                self.selected_song = song_button.song
                b.select()
            else:
                b.deselect()
        self.play_button.disable = (self.selected_song is None)
        if self.selected_song is not None:
            sm = self.parent.manager
            music_manager = sm.get_screen("play")
            music_manager.current_song = self.selected_song["file_name"]
            music_manager.previous_song_select_menu = "all songs"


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
        self.is_selected = False
        self.selected_color = (.2, .2, 1, 1)
        self.default_color = ()

    def select(self):
        if self.is_selected:
            return
        self.is_selected = True
        self.default_color = self.current_background_color
        self.current_background_color = self.selected_color

    def deselect(self):
        if not self.is_selected:
            return
        self.is_selected = False
        self.current_background_color = self.default_color


