from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.properties import ObjectProperty
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, Rectangle
from float_button import FloatButton


class SongViewer(ScrollView):

    song_grid = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(SongViewer, self).__init__(**kwargs)
        self.play_button = None
        self.song_buttons = []

    def generate_buttons(self, song_list):
        self.song_grid.clear_widgets()

        for song in song_list:
            sbutt = SongButton(song, font_size=self.height*0.2, on_press=self.select_song, size_hint=(None, None))#, width=self.width)
            print(sbutt.events())
            sbutt.bind(on_press=self.select_song)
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


class SongButton(Widget):

    def __init__(self, song, font_size=15, **kwargs): # height=30,
        super(SongButton, self).__init__(**kwargs)
        with self.canvas:
            Color((1, 1, 1, 1))
            Rectangle(pos=self.pos, size=self.size)
        self.font_size = font_size
        #self.add_widget(Label(text=song["title"] + " file_name = " + song["file_name"], bold=True, color=(0, 0, 0, 1),
                              #size_hint=(0.5, 0.6), pos_hint={"right": 0.95, "center_y": 0.5}, font_size=self.font_size))
        #self.add_widget(
            #Image(source=song["album_art_path"], size_hint=(0.3, 0.8), pos_hint={"x": 0.05, "center_y": 0.5}))
        self.song_file = song["file_name"]
        self.is_selected = False
        self.background_color = (1, 1, 1, 1)
        self.bind(background_color=self.test)

    def test(self, *args):
        print("test method for songbutton called")

    def select(self):
        self.is_selected = True
        self.background_color = (1, 0, 0, 1)

    def deselect(self):
        self.is_selected = False
        self.background_color = (1, 1, 1, 1)

    def on_press(self):
        print("on_press called")
        self.on_press
