from kivy.properties import ObjectProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import ListProperty
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget


class SongListViewer(ScrollView):

    song_grid = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(SongListViewer, self).__init__(**kwargs)
        self._play_button = None
        self.play_button = None
        self.song_buttons = []

    @property  # is property for debugging purposes. remove when done.
    def play_button(self):
        return self._play_button

    @play_button.setter
    def play_button(self, value):
        self._play_button = value

    def generate_buttons(self, song_list):
        self.song_grid.clear_widgets()

        for song in song_list:
            sbutt = ListSongButton(song, on_release=self.select_song)
            self.song_buttons.append(sbutt)
            self.song_grid.add_widget(sbutt)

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


class ListSongButton(ButtonBehavior, Widget):

    album_art = ObjectProperty(None)
    song_info = ObjectProperty(None)

    on_press_color = ListProperty([.2, .2, 1, 1])
    background_color = ListProperty([1, 1, 1, 1])

    def __init__(self, song, **kwargs):
        self._on_press_from_kwargs = kwargs.pop("on_press", None)
        super(ListSongButton, self).__init__(**kwargs)
        self.song_file = song["file_name"]
        try:
            self.album_cover.source = "../Album Covers/Originals/" + song["album_cover"]
        except KeyError:
            self.album_cover.source = "../Album Covers/Resized/NoArt.jpg"

        self.song_info.text = song["title"]
        self.is_selected = False
        self.deselected_color = (1, 1, 1, 1)
        self.selected_color = (1, 0, 0, 1)
        self.background_color = self.deselected_color
        self.current_background_color = self.background_color
        self.bind(background_color=lambda obj, nv: self.update_color())

    def select(self):
        self.is_selected = True
        music_manager = self.parent.parent.parent.parent.get_screen("autonomous music player")
        music_manager.current_song = self.song_file
        music_manager.previous_song_select_menu = "all song select menu"
        self.background_color = self.selected_color

    def deselect(self):
        self.is_selected = False
        self.background_color = self.deselected_color

    def update_color(self):
        self.current_background_color = self.background_color

    def on_press(self):
        self.current_background_color = self.on_press_color
        if callable(self._on_press_from_kwargs):
            self._on_press_from_kwargs()

    def on_touch_up(self, touch):
        super(ListSongButton, self).on_touch_up(touch)
        self.current_background_color = self.background_color

