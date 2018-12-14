# from guitar_playing_animation import GuitarPlayingAnimation
import json
from threading import Thread

from kivy.core.window import Window
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen

import Pi.Conductor
import Pi.Guitar


class AutonomousMusicPlayer(Screen):

    guitar = Pi.Guitar.Guitar(15, emulate_hardware=True)

    guitar_animation = ObjectProperty(None)
    music_manager = ObjectProperty(None)
    rating_popup_window = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AutonomousMusicPlayer, self).__init__(**kwargs)
        self.size = Window.size
        self.mode = "playing"
        # current song is the name of the midi file that the song is made from
        self.current_song = ""
        self.user_rating = 0
        self.s = None
        self.hook = None

    def on_pre_enter(self):
        self.guitar_animation.start_tracking_pistons()
        # something to do with running the guitar code in a separate thread.
        '''if self.hook:
            self.s.stop = True
            self.guitar.arduino.serial.status = 0
        self.s = Pi.Conductor.Song({"file_name": self.current_song}, self.guitar)
        self.hook = Thread(target=self.s.play)
        self.hook.start()'''

    def on_leave(self):
        # self.s.stop = True
        # self.guitar.arduino.serial.status = 0
        self.guitar_animation.stop_tracking_pistons()

    def toggle_pause_play(self):
        if self.mode == "playing":
            self.music_manager.pause_play_button.source = "Images/PlayButton.png"
            self.mode = "paused"
        elif self.mode == "paused":
            self.music_manager.pause_play_button.source = "Images/PauseButton.png"
            self.mode = "playing"
        else:
            print("invalid mode: ", self.mode)

    def get_user_rating(self):
        self.rating_popup_window.open()
        return 1

    def add_play_to_statistics(self):
        # TODO
        # add GUI 1-5 star rating system
        pass

    def exit(self, song_finished=False):
        try:
            with open("../MidiFiles/song_statistics.json", "r") as song_file:
                songs = json.loads(song_file.read())
        except FileNotFoundError:
            songs = {}
        if self.current_song not in songs:
            songs[self.current_song] = {"play_instances": [], "num_plays": 0, "avg_rating": None}

        if song_finished:
            rating = self.get_user_rating()
        else:
            rating = None
        statistics_to_be_added = {"did_finish": song_finished, "duration": 0, "rating": rating}
        try:
            songs[self.current_song]["play_instances"].append(statistics_to_be_added)
        except KeyError:
            songs[self.current_song]["play_instances"] = [statistics_to_be_added]
        try:
            songs[self.current_song]["num_plays"] += 1
        except KeyError:
            songs[self.current_song]["num_plays"] = 1

        total_rating = 0
        num_ratings = 0
        for play_instance in songs[self.current_song]["play_instances"]:
            if play_instance["rating"] is not None:
                total_rating += rating
                num_ratings += 1
        if num_ratings != 0:
            songs[self.current_song]["avg_rating"] = total_rating / num_ratings

        with open("../MidiFiles/song_statistics.json", "w") as song_file:
            song_file.write(json.dumps(songs))

        self.manager.transition.direction = "right"
        self.manager.current = "song select menu"
