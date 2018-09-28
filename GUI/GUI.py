from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.properties import NumericProperty, ObjectProperty
from kivy.uix.label import Label
from kivy.core.window import Window

class MainMenu(Widget):
    song_select_menu_button = ObjectProperty(None)
        
    def __init__(self, **kwargs):
        super(MainMenu, self).__init__(**kwargs)
        self.size = Window.size
        self.song_select_menu_button.text = "Song Select"
        self.song_select_menu_button.bind(on_release=guitar_menus.change_menus)
        
        
class SongSelectMenu(Widget):
    
    main_menu_button = ObjectProperty(None)
    
    song_grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
    song_viewer = ScrollView(size_hint=(1, None), size=(Window.width/2, Window.height/2))
    
    def __init__(self, **kwargs):
        super(SongSelectMenu, self).__init__(**kwargs)
        self.size = Window.size
        self.main_menu_button.text = "Main Menu"
        self.main_menu_button.bind(on_release=guitar_menus.change_menus)
        self.song_grid.bind(minimum_height=self.song_grid.setter('height'))
        for i in range (0, 100):
            self.song_grid.add_widget(Button(text="i = "+str(i), size_hint_y=None, height=40, background_normal='', background_color=(1, 1, 1, 1), color=(0, 0, 0, 1), bold=True))
        self.song_viewer.center_x=self.center_x
        self.song_viewer.y= self.height * 3 / 8
        self.song_viewer.add_widget(self.song_grid)
        self.add_widget(self.song_viewer)
        
    def generate_song_list():
        pass
        
class Rectangle(Widget):
	pass

class MainApp(App):
    
    def build(self):
        self.parent = Widget()
        self.main_menu = MainMenu()
        self.song_select_menu = SongSelectMenu()
        self.parent.add_widget(self.song_select_menu)
        return self.parent
    
    def change_menus(self, button):
        #use id (if button == main_menu_button) instead of text
        if button.text == "Song Select":
            self.parent.clear_all
            self.parent.add_widget(self.song_select_menu)
        if button.text == "Main Menu":
            self.parent.remove_widget(self.song_select_menu)
            self.parent.add_widget(self.main_menu)


if __name__ == "__main__":
    guitar_menus = MainApp()
    guitar_menus.run()
