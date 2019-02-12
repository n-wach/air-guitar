from kivy.properties import ObjectProperty, ListProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.widget import Widget


class SongGridViewer(GridLayout):

    def __init__(self, **kwargs):
        super(SongGridViewer, self).__init__(**kwargs)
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
    current_background_color = ListProperty(None)
    down_color = ListProperty(None)

    def __init__(self, song, **kwargs):
        super(GridSongButton, self).__init__(**kwargs)
        self.bind(background_color=self.current_background_color.prop.set)
        self.song_file = song["file_name"]
        try:
            self.album_cover.source = "../Album Covers/Originals/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/Resized/NoArt.jpg"
        self.song_info.text = song["title"]

    def play_song(self):
        sm = self.parent.parent.parent
        music_manager = sm.get_screen("autonomous music player")
        music_manager.current_song = self.song_file
        music_manager.previous_song_select_menu = "limited song select menu"
        sm.transition.direction = "left"
        sm.current = "autonomous music player"


