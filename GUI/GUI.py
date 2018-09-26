from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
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
    song_list = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super(SongSelectMenu, self).__init__(**kwargs)
        self.size = Window.size
        self.main_menu_button.text = "Main Menu"
        self.main_menu_button.bind(on_release=guitar_menus.change_menus)
        #for i in range (0, 50):
        #    self.song_list.add_widget(Button(text = "i = " + str(i)))
        
        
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
