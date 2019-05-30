import os
import sys

from kivy.app import App
from kivy.uix.screenmanager import Screen


class AdminScreen(Screen):

    def back(self):
        App.get_running_app().sm.current = "best songs"

    def exit(self):
        sys.exit(1)

    def shutdown(self):
        os.system("sudo shutdown now")
