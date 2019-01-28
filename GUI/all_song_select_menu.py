import json

from kivy.clock import Clock
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen

#import Pi.Conductor


class AllSongSelectMenu(Screen):

    play_button = ObjectProperty(None)
    song_viewer = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AllSongSelectMenu, self).__init__(**kwargs)
        song_file = open("../MidiFiles/songs.json")
        self.songs = json.loads(song_file.read())
        song_file.close()
        self.songs = sorted(self.songs, key=lambda kv: kv["title"])

        # def foo(t):
        #     music_player = self.manager.get_screen("autonomous music player")
        #     for s in self.songs:
        #         song = Pi.Conductor.Song({"file_name": "../MidiFiles/"+s["file_name"]}, music_player.guitar)
        #         song.path()
        #
        # Clock.schedule_once(foo)

        self.mode = ""
        self.song_viewer.play_button = self.play_button
        self.return_scheduler = None
        self.change_mode("autonomous")

    def on_pre_enter(self):
        self.song_viewer.deselect_buttons()
        self.return_scheduler = Clock.schedule_once(self.return_to_limited_song_select_menu, 300)

    def on_touch_down(self, touch):
        super(AllSongSelectMenu, self).on_touch_down(touch)
        Clock.unschedule(self.return_scheduler)
        self.return_scheduler = Clock.schedule_once(self.return_to_limited_song_select_menu, 300)

    def on_leave(self, *args):
        Clock.unschedule(self.return_scheduler)

    def return_to_limited_song_select_menu(self, *args):
        self.manager.transition.direction = "right"
        self.manager.current = "limited song select menu"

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


