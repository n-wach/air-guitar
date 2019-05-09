# from guitar_playing_animation import GuitarPlayingAnimation
import json
import os.path
import time
from datetime import datetime
from json import JSONDecodeError

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.properties import ObjectProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget
from kivy.vector import Vector

import GUI.settings
from GUI import settings
from GUI.rating_popup import RatingPopup
from Pi.conductor import Conductor, ConductorException
from Pi.hardware import MidiDevice


class PlayScreen(Screen):

    guitar_animation = ObjectProperty(None)
    music_manager = ObjectProperty(None)
    song_title_label = ObjectProperty(None)
    album_cover_image = ObjectProperty(None)

    MIDI_FILES_DIR = "../MidiFiles/"

    def __init__(self, **kwargs):
        super(PlayScreen, self).__init__(**kwargs)
        self.size = Window.size
        self.mode = "playing"
        # current song is path to the midi file that the song is made from
        self.current_song = "DragonMode.mid"
        self.previous_song_select_menu = "best songs"
        self.last_play_time = 0
        self.play_duration = 0
        self.rating = -1
        GUI.settings.apply(self)

    def on_pre_enter(self):
        self.rating = -1
        if GUI.settings.WILL_EMULATE:
            g = Conductor.get_guitar(emulated=True)
            m = MidiDevice(g.arduino)
        else:
            g = Conductor.get_guitar(emulated=False)
            m = MidiDevice(g.arduino)
        Conductor.play_song_async(self.MIDI_FILES_DIR + self.current_song, midi_output=m, hardware_output=g,
                                  on_complete_function=lambda: Clock.schedule_once(lambda dt: self.stop_and_exit(), 2))
        # use resume_song to set mode to "playing"
        self.resume_song()
        self.guitar_animation.start_tracking_pistons()
        self.set_song_title_and_image()

    def on_pre_leave(self):
        Conductor.stop_song()
        self.pause_song()
        self.guitar_animation.stop_tracking_pistons()
        self.record_statistics()

    def toggle_pause_play(self):
        if self.mode == "playing":
            self.pause_song()
        elif self.mode == "paused":
            self.resume_song()
        else:
            raise Exception("bad mode:", self.mode)

    def pause_song(self):
        self.music_manager.toggle_play_button.source = "Images/PlayButton.png"
        Conductor.pause()
        self.mode = "paused"
        self.play_duration += time.time() - self.last_play_time

    def resume_song(self):
        self.music_manager.toggle_play_button.source = "Images/PauseButton.png"
        Conductor.resume()
        self.mode = "playing"
        self.last_play_time = time.time()

    def stop_and_exit(self):
        self.manager.current = self.previous_song_select_menu
        self.manager.transition.direction = "right"

    def set_song_title_and_image(self):
        with open(self.MIDI_FILES_DIR + "songs.json", "r") as song_file:
            songs = json.loads(song_file.read())
        current_song_file_name_only = self.current_song[self.current_song.rfind('/')+1:]
        song_info_from_file = list(filter(lambda x: x["file_name"] == current_song_file_name_only, songs))
        if len(song_info_from_file) == 0:
            if self.current_song == "Unknown":
                self.song_title_label.text = "Unknown Song"
                self.album_cover_image.source = "../Album Covers/NoArt.jpg"
            else:
                raise Exception("Tried to play " + current_song_file_name_only + ", a song not in songs.json")
        else:
            try:
                self.song_title_label.text = song_info_from_file[0]["title"]
            except KeyError:
                self.song_title_label.text = current_song_file_name_only
            try:
                self.album_cover_image.source = "../Album Covers/Originals/" + song_info_from_file[0]["album_cover"]
            except KeyError:
                self.album_cover_image.source = "../Album Art/Originals/NoArt.jpg"

    def get_user_rating(self):
        RatingPopup(on_dismiss=self.update_rating_from_popup).open()

    def update_rating_from_popup(self, popup):
        self.rating = popup.rating

    def record_statistics(self):
        song_statistics_path = self.MIDI_FILES_DIR + "song_statistics.json"
        statistics_to_be_added = {"duration": self.play_duration, "rating": self.rating, "date_played": datetime.today().strftime("%d-%B-%Y %H:%M:%S")}

        try:
            with open(song_statistics_path, "r") as song_file:
                c = song_file.read()
                if c == "":
                    raise FileNotFoundError
                try:
                    songs = json.loads(c)
                except JSONDecodeError:
                    self.archive_file(song_file, appended_text="(error occurred while reading this statistics file)",
                                      relative_dir_path=self.MIDI_FILES_DIR + "unreadable_song_statistics")
                    raise FileNotFoundError
        except FileNotFoundError:
            songs = {}
        if self.current_song not in songs:
            songs[self.current_song] = {"play_instances": [], "num_plays": 0, "avg_rating": None}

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
            try:
                if play_instance["rating"] != -1:
                    total_rating += play_instance["rating"]
                    num_ratings += 1
            except KeyError:
                pass
        if num_ratings != 0:
            songs[self.current_song]["avg_rating"] = total_rating / num_ratings
        else:
            songs[self.current_song]["avg_rating"] = None

        with open(self.MIDI_FILES_DIR + "song_statistics.json", "w+") as song_file:
            song_file.write(json.dumps(songs, indent=4, sort_keys=True))

    def archive_file(self, file, appended_text="", relative_dir_path="", absolute_dir_path="", copy_number=1):
        if absolute_dir_path != "":
            dir_path_to_be_used = absolute_dir_path
            if not os.path.isdir(absolute_dir_path):
                os.mkdir(absolute_dir_path)
        else:
            dir_path_to_be_used = relative_dir_path
            if not os.path.isdir(relative_dir_path):
                os.mkdir(relative_dir_path)
        full_file_name = file.name.split("/")[-1]
        file_name = full_file_name.split(".")[0]
        file_ending = "." + full_file_name.split(".")[1]
        new_file_path = dir_path_to_be_used + "/" + file_name + "_(archive_#" + str(copy_number) + ")"
        if os.path.isfile(new_file_path + file_ending) or os.path.isfile(new_file_path + "_" + appended_text + file_ending):
            self.archive_file(file, appended_text=appended_text, relative_dir_path=relative_dir_path,
                              absolute_dir_path=absolute_dir_path, copy_number=copy_number+1)
            return
        else:
            with open(new_file_path + "_" + appended_text + file_ending, "w+") as w:
                file.seek(0)
                w.write(file.read())


class GuitarPlayingAnimation(FloatLayout):
    # Paul told me to put the trues in there
    fretboard_origin_multipliers = (.75 * (True + True * False), .55)
    fretboard_vector_multipliers = (-.415, .012)
    pistons_plate = ObjectProperty(None)
    pistons = ObjectProperty(None)
    move_button = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(GuitarPlayingAnimation, self).__init__(**kwargs)
        self.fretboard_origin = Vector(0, 0)
        self.fretboard_vector = Vector(0, 0)
        self.piston_widgets_list = []
        self.multiplier = 0
        self.has_been_opened_before = False
        self.emulated = settings.WILL_EMULATE

        for i in range(0, 24):
            self.piston_widgets_list.append(Piston())

    def start_tracking_pistons(self):
        self.fretboard_origin = Vector(self.fretboard_origin_multipliers)
        self.fretboard_vector = Vector(self.fretboard_vector_multipliers)

        self.pistons_plate.pos_hint = {"center": self.fretboard_origin}

        # add pistons to pistons_plate
        if not self.has_been_opened_before:
            for piston in self.piston_widgets_list:
                self.pistons.add_widget(piston)
            self.has_been_opened_before = True

        self.multiplier = 0
        Clock.schedule_interval(self.update_animation, 1 / 30)

    def stop_tracking_pistons(self):
        Clock.unschedule(self.update_animation)

    def update_animation(self, delta_time):
        try:
            info = Conductor.get_active_guitar_info()
        except ConductorException:
            return

        current_pos = info["motor_position"]
        guitar = Conductor.get_guitar(emulated=self.emulated)
        max_pos = max(guitar.states, key=lambda state: state.motor_position).motor_position
        min_pos = min(guitar.states, key=lambda state: state.motor_position).motor_position
        self.multiplier = (current_pos - min_pos) / max_pos
        self.pistons_plate.pos_hint = {"center": self.fretboard_origin + self.fretboard_vector * self.multiplier}

        # these are just graphical pistons so it doesn't matter that we retract all of them
        for piston in self.piston_widgets_list:
            piston.retract()
        piston_array = info["last_values"]
        for p in piston_array:
            self.piston_widgets_list[p.row + p.string * 4].extend()


class Piston(Widget):

    def extend(self):
        self.color = self.extended_color

    def retract(self):
        self.color = self.retracted_color
