import os

from kivy.app import App
from kivy.uix.screenmanager import Screen


class AdminScreen(Screen):

    def back(self):
        App.get_running_app().sm.current = "best songs"

    def exit(self):
        os._exit(1)

    def shutdown(self):
        os.system("sudo shutdown now")
