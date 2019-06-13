# from guitar_playing_animation import GuitarPlayingAnimation
import json
import os.path
import time
from datetime import datetime
from json import JSONDecodeError
from math import cos, sin, pi

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Mesh
from kivy.properties import ObjectProperty, NumericProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.slider import Slider
from kivy.uix.widget import Widget
from kivy.vector import Vector

import GUI
import GUI.settings
from GUI import settings
from Pi.conductor import Conductor, ConductorException, SongCache
from Pi.hardware import MidiDevice


# from pidev import Arduino, SerialMaster


class PlayScreen(Screen):
    toggle_synth = ObjectProperty(None)
    toggle_play = ObjectProperty(None)
    guitar_animation = ObjectProperty(None)
    song_title_label = ObjectProperty(None)
    album_cover_image = ObjectProperty(None)
    total_time = ObjectProperty(None)
    current_time = ObjectProperty(None)
    time_slider = ObjectProperty(None)
    rater = ObjectProperty(None)

    MIDI_FILES_DIR = "../MidiFiles/"

    def __init__(self, **kwargs):
        super(PlayScreen, self).__init__(**kwargs)
        self.size = Window.size
        self.mode = "playing"
        self.use_synth = True
        self.enable_synth()
        self.time_slider.bind(value=self.slider_change)

        # current song is path to the midi file that the song is made from
        self.current_song = None
        self.last_play_time = 0
        self.play_duration = 0
        self.rating = -1
        self.current_path = None
        if GUI.settings.WILL_EMULATE:
            m = None #MidiDevice(Arduino(SerialMaster(baud=115200), 16))
            g = Conductor.get_guitar(emulated=True)
        else:
            g = Conductor.get_guitar(emulated=False)
            m = MidiDevice(g.arduino)
        Conductor.ACTIVE_MIDI_OUT = m
        Conductor.ACTIVE_GUITAR = g
        Conductor.ON_COMPLETE = lambda: Clock.schedule_once(lambda dt: App.get_running_app().stop_playing_song(), 5)
        Conductor.start_play_thread()
        GUI.settings.apply(self)

    def on_pre_enter(self):
        self.enable_synth()
        if self.current_song:
            self.rating = -1
            try:
                self.song_title_label.text = self.current_song["title"]
            except KeyError:
                self.song_title_label.text = "Untitled"
            try:
                self.album_cover_image.source = "../Album Covers/Resized/" + self.current_song["album_cover"]
            except KeyError:
                self.album_cover_image.source = "../Album Covers/Resized/NoArt.jpg"
            try:
                self.current_path = SongCache.fetch_path(self.current_song["file_name"])
            except (AttributeError, AssertionError):
                self.current_path = None
            try:
                total_seconds = sum(node.duration for node in self.current_path) + sum(message.time for message in self.current_path[-1].midi_messages)
            except TypeError:
                total_seconds = 100
            self.total_time.text = time.strftime('%M:%S', time.gmtime(int(total_seconds)))
            self.time_slider.max = total_seconds
            Conductor.play_song(self.current_path)
            self.play_song()
            self.start_animating()
        self.rater.deselect_stars()

    def on_pre_leave(self):
        self.stop_animating()
        self.record_statistics()

    def slider_change(self, instance, value):
        if Conductor.IS_PAUSED.is_set():
            print("Slider Change", value)
            Conductor.seek_time(value)

    def start_animating(self):
        self.guitar_animation.start_tracking_pistons()
        Clock.schedule_interval(self.do_animate, 1 / 5)

    def stop_animating(self):
        Clock.unschedule(self.do_animate)

    def do_animate(self, *args):
        self.current_time.text = time.strftime('%M:%S', time.gmtime(int(Conductor.SONG_TIME)))
        self.time_slider.value = Conductor.SONG_TIME
        self.guitar_animation.update_animation()

    def toggle_synth_a(self):
        if self.use_synth:
            self.disable_synth()
        else:
            self.enable_synth()

    def disable_synth(self):
        self.toggle_synth.text = "Enable Background Track"
        self.use_synth = False
        Conductor.set_use_synth(False)

    def enable_synth(self):
        self.toggle_synth.text = "Disable Background Track"
        self.use_synth = True
        Conductor.set_use_synth(True)

    def toggle_pause_play(self):
        if self.mode == "playing":
            self.pause_song()
        elif self.mode == "paused":
            self.play_song()
        else:
            raise Exception("bad mode:", self.mode)

    def pause_song(self):
        self.toggle_play.source = "Images/PlayButton.png"
        Conductor.pause()
        self.mode = "paused"
        self.play_duration += time.time() - self.last_play_time

    def play_song(self):
        self.toggle_play.source = "Images/PauseButton.png"
        Conductor.resume()
        self.mode = "playing"
        self.last_play_time = time.time()

    def record_statistics(self):
        if not self.current_song:
            return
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
        if self.current_song["file_name"] not in songs:
            songs[self.current_song["file_name"]] = {"play_instances": [], "num_plays": 0, "avg_rating": None}

        try:
            songs[self.current_song["file_name"]]["play_instances"].append(statistics_to_be_added)
        except KeyError:
            songs[self.current_song["file_name"]]["play_instances"] = [statistics_to_be_added]
        try:
            songs[self.current_song["file_name"]]["num_plays"] += 1
        except KeyError:
            songs[self.current_song["file_name"]]["num_plays"] = 1

        total_rating = 0
        num_ratings = 0
        for play_instance in songs[self.current_song["file_name"]]["play_instances"]:
            try:
                if play_instance["rating"] != -1:
                    total_rating += play_instance["rating"]
                    num_ratings += 1
            except KeyError:
                pass
        if num_ratings != 0:
            songs[self.current_song["file_name"]]["avg_rating"] = total_rating / num_ratings
        else:
            songs[self.current_song["file_name"]]["avg_rating"] = None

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


class TimeSlider(Slider):
    def __init__(self, **kwargs):
        super(TimeSlider, self).__init__(**kwargs)

    def on_touch_down(self, touch):
        super(TimeSlider, self).on_touch_down(touch)
        if self.collide_point(*touch.pos):
            Conductor.pause()
            return True

    def on_touch_up(self, touch):
        super(TimeSlider, self).on_touch_up(touch)
        if self.parent.parent.mode == "playing" and Conductor.IS_PAUSED.is_set():
            self.parent.parent.play_song()
            return True


class GuitarPlayingAnimation(FloatLayout):
    # Paul told me to put the trues in there
    fretboard_origin_multipliers = (.749 * (True + True * False), .506)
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

    def update_animation(self):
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
            self.piston_widgets_list[3 - p.row + p.string * 4].extend()


class Piston(Widget):

    def extend(self):
        self.color = self.extended_color

    def retract(self):
        self.color = self.retracted_color


class RatingWidget(Widget):
    rating_stars = ObjectProperty(None)
    rating = NumericProperty(0)

    def __init__(self, **kwargs):
        super(RatingWidget, self).__init__(**kwargs)
        self.rating = -1
        self.star_buttons = []

        # def foo():
        #     for i in range(5):
        #         butt = StarButton(rating_value=i + 1, on_press=self.set_rating)
        #         self.rating_stars.add_widget(butt)
        #         self.star_buttons.append(butt)
        #     self.set_rating(0)

        GUI.settings.apply(self)

    def set_rating(self, rater):
        if isinstance(rater, StarButton):
            new_rating = rater.rating_value
        elif isinstance(rater, int):
            new_rating = rater
        else:
            raise TypeError

        if new_rating == self.rating:
            return
        elif new_rating == 0:
            self.rating = -1
        else:
            self.rating = new_rating

        for star in self.rating_stars.children:
            if star.rating_value <= new_rating:
                star.select()
            else:
                star.deselect()

    def deselect_stars(self):
        for star in self.rating_stars.children:
            star.deselect()
        self.rating = -1


class StarButton(ButtonBehavior, Widget):

    current_color = ObjectProperty((1, 1, 1, 1))
    deselected_color = ObjectProperty((1, 1, 1, 1))
    selected_color = ObjectProperty((1, 1, 0, 1))
    down_color = ObjectProperty((1, 0, 0, 1))

    def __init__(self, rating_value=None, **kwargs):
        super(StarButton, self).__init__(**kwargs)

        self.rating_value = rating_value
        self.is_selected = False

        self.bind(current_color=lambda obj, nv: self.update_star())
        self.bind(pos=lambda obj, nv: self.update_star())
        self.bind(size=lambda obj, nv: self.update_star())
        self.bind(selected_color=lambda obj, nv: self.update_star())
        self.bind(deselected_color=lambda obj, nv: self.update_star())

        self.update_star()

    def update_star(self):
        self.canvas.clear()
        self.canvas.add(Color(*self.current_color))
        self.canvas.add(self.build_star())

    def build_star(self):
        vertices = [self.center_x, self.center_y, 0, 0]
        indices = [0]
        theta_step = pi / 5
        theta_start = pi / 2
        max_radius = min([self.height, self.width]) / 2
        for i in range(10):
            radius_multiplier = max_radius * (1 + ((i + 1) % 2)) / 2
            x = self.center_x + radius_multiplier * cos(theta_start + i * theta_step)
            y = self.center_y + radius_multiplier * sin(theta_start + i * theta_step)
            vertices.extend([x, y, 0, 0])
            indices.append(i + 1)
        indices.append(1)

        return Mesh(vertices=vertices, indices=indices, mode="triangle_fan")

    def select(self):
        self.is_selected = True
        self.current_color = self.selected_color

    def deselect(self):
        self.is_selected = False
        self.current_color = self.deselected_color

    def on_press(self):
        self.current_color = self.down_color

    def on_touch_up(self, touch):
        super(StarButton, self).on_touch_up(touch)
        if self.is_selected is True:
            self.current_color = self.selected_color
        else:
            self.current_color = self.deselected_color
