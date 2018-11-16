from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.properties import ObjectProperty


class SongViewer(ScrollView):

    song_grid = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(SongViewer, self).__init__(**kwargs)
        self.play_button = None
        self.song_buttons = []
        # self.song_grid.bind(minimum_height=self.song_grid.setter('height'))

    def generate_buttons(self, song_list):
        self.song_grid.clear_widgets()

        for song in song_list:
            butt = SongButton(song, height=50, font_size=25, on_press=self.select_song)
            self.song_buttons.append(butt)
            self.song_grid.add_widget(butt)
            
    def select_song(self, button):
        song_is_selected = button.is_selected
        self.deselect_buttons()
        if not song_is_selected:
            button.select()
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


class SongButton(SelectableButton):

    def __init__(self, song, **kwargs):
        super(SongButton, self).__init__(text=song["title"] + " file_name = " + song["file_name"], size_hint_y=None,
                                         background_normal='', bold=True, color=(0, 0, 0, 1), **kwargs)
        self.song_file = song["file_name"]
