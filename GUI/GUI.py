from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.properties import NumericProperty, ObjectProperty

class MainMenu(Widget):
    pass




class GuitarMenusApp(App):
    def build(self):
        menu = MainMenu()
        return menu


if __name__ == "__main__":
    GuitarMenusApp().run()
