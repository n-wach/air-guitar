from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.properties import NumericProperty, ObjectProperty
from kivy.uix.label import Label
from kivy.core.window import Window
import os
import json



#MOVE SONG SELECT MENU AND ITS OTHER CLASSES INTO SEPARATE FILE



class MainMenu(Widget):
    song_select_menu_button = ObjectProperty(None)
        
    def __init__(self, **kwargs):
        super(MainMenu, self).__init__(**kwargs)
        self.size = Window.size
        self.song_select_menu_button.text = "Song Select"
        self.song_select_menu_button.id = "go to song select menu"
        self.song_select_menu_button.bind(on_release=guitar_menus.change_menus)
        
        
class SongSelectMenu(Widget):
    
    main_menu_button = ObjectProperty(None)
    play_button = ObjectProperty(None)
    
    song_grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
    song_viewer = ScrollView(size_hint=(1, None), size=(Window.width/2, Window.height/2))
    
    def __init__(self, **kwargs):
        super(SongSelectMenu, self).__init__(**kwargs)
        
        self.size = Window.size
        self.main_menu_button.text = "To Main Menu"
        self.main_menu_button.id = "go to main menu"
        self.main_menu_button.bind(on_release=guitar_menus.change_menus)
        self.song_grid.bind(minimum_height=self.song_grid.setter('height'))
        self.generate_song_list()
        self.song_viewer.center_x=self.center_x
        self.song_viewer.y= self.height * 3 / 8
        self.song_viewer.add_widget(self.song_grid)
        self.add_widget(self.song_viewer)
        
    def generate_song_list(self):
        song_file = open("../MidiFiles/songs.json")
        self.songs = json.loads(song_file.read())
        song_file.close()
        self.song_buttons = []
        for song in self.songs:
            if song["is_autonomous"]:
                butt = SongButton(song)
                butt.bind(on_release=self.select_song)
                self.song_buttons.append(butt)
                self.song_grid.add_widget(butt)
            
    def select_song(self, button):
        self.deselect_songs(disable_play_button=False)
        self.play_button.disabled = False
        print("selected \"" + button.song_file +"\"")
        button.select()
        
    def deselect_songs(self, disable_play_button=True):
        if disable_play_button == True:
            self.play_button.disabled = True
        for b in self.song_buttons:
            b.deselect()
        
        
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
        super(SongButton, self).__init__(text=song["title"]+" file_name = "+song["file_name"], size_hint_y=None, height=40, background_normal='', color=(0, 0, 0, 1), bold=True, **kwargs)
        self.song_file = song["file_name"]

class MainApp(App):
    
    def build(self):
        self.parent = Widget()
        self.main_menu = MainMenu()
        self.song_select_menu = SongSelectMenu()
        self.parent.add_widget(self.song_select_menu)
        return self.parent
    
    def change_menus(self, button):
        #use id (if button == main_menu_button) instead of text
        print("button pressed, id = ", button.id)
        if button.id == "go to song select menu":
            self.parent.clear_widgets()
            self.song_select_menu.deselect_songs()
            self.parent.add_widget(self.song_select_menu)
        if button.id == "go to main menu":
            self.parent.clear_widgets()
            self.parent.add_widget(self.main_menu)


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
