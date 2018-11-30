from icon_button import IconButton
from guitar_playing_animation import GuitarPlayingAnimation
from kivy.core.window import Window
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen


class AutonomousMusicPlayer(Screen):

    guitar_animation = ObjectProperty(None)
    music_manager = ObjectProperty(None)

    def __init__(self, **kwargs):
        super(AutonomousMusicPlayer, self).__init__(**kwargs)
        self.size = Window.size
        self.mode = "playing"

    def on_pre_enter(self):
        self.guitar_animation.start_tracking_pistons()

    def on_leave(self):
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

    def exit(self, song_finished=False):
        # TODO
        # stop song and record that song was stopped and at what time
        with open("../MidiFiles/songs.json", "w+") as songs:
            if
            try:
                songs[self.current_song]["num_plays"] += 1
            except KeyError:
                songs[self.current_song]["num_plays"] = 1

            if song_finished:
                pass
            else:


        self.manager.transition.direction = "right"
        self.manager.current = "song select menu"
