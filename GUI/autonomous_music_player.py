import json

from kivy.core.window import Window
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen

import Pi.Conductor
import Pi.Guitar


# from rating_popup import RatingPopup


class AutonomousMusicPlayer(Screen):

    guitar = Pi.Guitar.Guitar(15, emulate_hardware=False)

    guitar_animation = ObjectProperty(None)
    music_manager = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AutonomousMusicPlayer, self).__init__(**kwargs)
        self.size = Window.size
        self.mode = "playing"
        # current song is the name of the midi file that the song is made from
        self.current_song = ""
        self.s = None

    def on_pre_enter(self):
        # something to do with running the guitar code in a separate thread.
        if self.s:
            self.s.stop = True
            self.guitar.arduino.serial.status = 0
        try:
            self.s = Pi.Conductor.Song({"file_name": self.current_song}, self.guitar)
            self.s.path()
            self.s.play_async()
        except FileNotFoundError:
            print("File not found")
        self.guitar_animation.start_tracking_pistons()

    def on_leave(self):
        if self.s:
            self.s.stop = True
        self.guitar.arduino.serial.status = 0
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
        RatingPopup(on_dismiss=self.record_statistics).open()

    def record_statistics(self, popup, song_finished=False):
        user_rating = popup.rating
        try:
            with open("../MidiFiles/song_statistics.json", "r") as song_file:
                songs = json.loads(song_file.read())
        except FileNotFoundError:
            songs = {}
        if self.current_song not in songs:
            songs[self.current_song] = {"play_instances": [], "num_plays": 0, "avg_rating": None}

        statistics_to_be_added = {"did_finish": song_finished, "duration": 0, "rating": user_rating}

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
                total_rating += play_instance["rating"]
                num_ratings += 1
        if num_ratings != 0:
            songs[self.current_song]["avg_rating"] = total_rating / num_ratings
        else:
            songs[self.current_song]["avg_rating"] = None

        with open("../MidiFiles/song_statistics.json", "w+") as song_file:
            song_file.write(json.dumps(songs))

        self.manager.transition.direction = "right"
        self.manager.current = "song select menu"

        return False

