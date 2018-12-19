from kivy.properties import ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget


class SongViewer(ScrollView):

    song_grid = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(SongViewer, self).__init__(**kwargs)
        self.play_button = None
        self.song_buttons = []

    def generate_buttons(self, song_list):
        self.song_grid.clear_widgets()

        for song in song_list:
            sbutt = SongButton(song, on_press=self.select_song)
            self.song_buttons.append(sbutt)
            self.song_grid.add_widget(sbutt)
            pass

    def select_song(self, song_button):

        song_is_selected = song_button.is_selected
        self.deselect_buttons()
        if not song_is_selected:
            song_button.select()
            self.play_button.disabled = False

    def deselect_buttons(self, keep_play_button_enabled=False):
        for b in self.song_buttons:
            b.deselect()
        if not keep_play_button_enabled:
            self.play_button.disabled = True


class SelectableButton(Button):
    def __init__(self, **kwargs):
        super(SelectableButton, self).__init__(**kwargs)
        self.is_selected = False
        self.background_color = (1, 1, 1, 1)

    def select(self):
        self.is_selected = True
        self.background_color = (1, 0, 0, 1)

    def deselect(self):
        self.is_selected = False
        self.background_color = (1, 1, 1, 1)


class SongButton(ButtonBehavior, Widget):

    album_art = ObjectProperty(None)
    song_info = ObjectProperty(None)

    def __init__(self, song, **kwargs):
        super(SongButton, self).__init__(**kwargs)
        self.song_file = song["file_name"]
        # something is wrong in the try-accept statement
        try:
            self.album_cover.source = "../Album Covers/Originals/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/Resized/NoArt.jpg"
        self.song_info.text = song["title"]
        self.is_selected = False
        self.background_color = (1, 1, 1, 1)
        self.height = 30

    def select(self):
        self.is_selected = True
        self.parent.parent.parent.parent.get_screen("autonomous music player").current_song = "../MidiFiles/"+self.song_file
        self.background_color = (1, 0, 0, 1)

    def deselect(self):
        self.is_selected = False
        self.background_color = (1, 1, 1, 1)


