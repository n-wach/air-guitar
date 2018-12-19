# from guitar_playing_animation import GuitarPlayingAnimation
import json
from threading import Thread
from functools import partial

from kivy.core.window import Window
from kivy.properties import ObjectProperty, NumericProperty, StringProperty
from kivy.uix.screenmanager import Screen, NoTransition, SlideTransition
from rating_popup import RatingPopup

import Pi.Conductor
import Pi.Guitar


class AutonomousMusicPlayer(Screen):

    guitar = Pi.Guitar.Guitar(15, emulate_hardware=True)

    guitar_animation = ObjectProperty(None)
    music_manager = ObjectProperty(None)
    song_title_label = ObjectProperty(None)
    album_cover_image = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AutonomousMusicPlayer, self).__init__(**kwargs)
        self.size = Window.size
        self.mode = "playing"
        # current song is path to the midi file that the song is made from
        self.current_song = "Unknown"
        self.s = None
        self.hook = None
        self.is_playing = False

    def on_pre_enter(self):
        self.manager.transition = NoTransition()
        self.manager.current = "loading screen"
        # something to do with running the guitar code in a separate thread.
        if self.hook:
            self.s.stop = True
            self.guitar.arduino.serial.status = 0
        self.s = Pi.Conductor.Song({"file_name": self.current_song}, self.guitar)
        self.hook = Thread(target=self.s.play)
        self.hook.start()
        while self.s._path is not None:
            pass
        self.manager.transition = SlideTransition()
        self.manager.current = "autonomous music player"
        self.guitar_animation.start_tracking_pistons()
        self.set_song_title_and_image()

    def set_song_title_and_image(self):
        with open("../MidiFiles/songs.json", "r") as song_file:
            songs = json.loads(song_file.read())
        current_song_name_only = self.current_song[self.current_song.rfind('/')+1:]
        song_info_from_file = list(filter(lambda x: x["file_name"] == current_song_name_only, songs))
        if len(song_info_from_file) == 0:
            if self.current_song == "Unknown":
                self.song_title_label.text = "Unknown Song"
                self.album_cover_image.source = "../Album Covers/NoArt.jpg"
            else:
                raise Exception("Tried to play " + current_song_name_only + ", a song not in songs.json")
        else:
            try:
                self.song_title_label.text = song_info_from_file[0]["title"]
            except KeyError:
                self.song_title_label.text = song_info_from_file[0]["title"]
            try:
                self.album_cover_image.source = "../Album Covers/Originals/" + song_info_from_file[0]["album_cover"]
            except KeyError:
                self.album_cover_image.source = "../Album Art/Originals/NoArt.jpg"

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
