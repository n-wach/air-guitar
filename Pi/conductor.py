import logging
import os
import pickle
from threading import Thread
from time import sleep, time

import mido

import Pi.composing
import Pi.hardware

# import pidev

log = logging.Logger("Conductor", logging.DEBUG)


class ConductorException(RuntimeError):
    pass


class PathNode:
    """Simplification of Tabulation to avoid recursive objects for saving to disk"""
    def __init__(self, tabulation):
        frame = tabulation.frame
        self.notes = frame.all_notes
        self.midi_messages = frame.midi_messages
        self.guitar_channel = frame.guitar_channel
        self.previous_notes = frame.previous_frame.all_notes if frame.previous_frame else []
        self.duration = frame.duration
        self.msg_duration = frame.msg_duration
        self.state = tabulation.state


class SongCache:
    ENABLE_CACHE = True

    CACHE_VERSION = "ery cool 2 pi"
    CACHE_PATH_PREFIX = "../Paths/"
    LASTEST_CACHE = CACHE_PATH_PREFIX + "v{}".format(CACHE_VERSION)

    @staticmethod
    def fetch_path(midi_filename, guitar, version=CACHE_VERSION):
        if SongCache.ENABLE_CACHE and not os.path.exists(SongCache.LASTEST_CACHE):
            os.makedirs(SongCache.LASTEST_CACHE)

        song_name = midi_filename.split("/")[-1].split(".")[-2]
        print(song_name)
        cached_path = "../Paths/v{}/{}.path".format(version, song_name)

        if os.path.exists(cached_path) and SongCache.ENABLE_CACHE:
            # fetch from cache
            with open(cached_path, "rb") as file:
                return pickle.load(file)
        else:
            if version != SongCache.CACHE_VERSION:
                raise ConductorException("Path not found for version '{}'. Can only generate for current version".format(version))
            pathed_tabulations = SongCache.generate_path(midi_filename, guitar)

            print("Path generated")

            path = []
            for tab in pathed_tabulations:
                path.append(PathNode(tab))

            if SongCache.ENABLE_CACHE:
                with open(cached_path, "wb+") as file:
                    pickle.dump(path, file)

            return path

    @staticmethod
    def generate_path(midi_filename, guitar):
        midi = Pi.composing.StandardizedMidiSong("../MidiFiles/" + midi_filename)
        frames = Pi.composing.Framer.generate_frames_from_midi(midi, guitar, midi.num_tracks == 1)
        song = Pi.composing.Song(frames)
        return song.get_path(guitar)

    @staticmethod
    def populate_cache(midi_filenames):
        guitar = Conductor.get_guitar(True, None)
        for midi_filename in midi_filenames:
            print("Caching " + midi_filename)
            SongCache.fetch_path(midi_filename, guitar)

    @staticmethod
    def cache_all():
        files = os.listdir("../MidiFiles")
        midi_files = filter(lambda file: file.endswith(".midi") or file.endswith(".mid"), files)
        SongCache.populate_cache(midi_files)


class Conductor:
    CONTINUE_PLAYING = True
    PAUSE_PLAYBACK = False
    SONG_PLAYING = False

    HARDWARE_GUITAR = None
    EMULATED_GUITAR = None

    ACTIVE_GUITAR = None

    @staticmethod
    def should_continue_playing():
        while Conductor.PAUSE_PLAYBACK and Conductor.CONTINUE_PLAYING:
            sleep(0.1)

        if not Conductor.CONTINUE_PLAYING:
            return False

        return True

    @staticmethod
    def play_song(midi_filename, hardware_output=None, midi_output=None, on_complete_function=lambda: None):
        try:
            if midi_output:
                midi_output.reset()

            Conductor.stop_song()
            Conductor.CONTINUE_PLAYING = True
            Conductor.SONG_PLAYING = True
            Conductor.PAUSE_PLAYBACK = False
            Conductor.ACTIVE_GUITAR = hardware_output

            print("Fetching path...")

            # just emulate guitar if we aren't given an output
            if not hardware_output:
                hardware_output = Conductor.get_guitar(emulated=True)

            path = SongCache.fetch_path(midi_filename, hardware_output)
            print("Playing...")
            start_time = time()
            last_midi = time()

            for path_node in path:
                if not Conductor.should_continue_playing():
                    print("Stopped")
                    return

                # start moving immediately if nothing is being played
                if len(path_node.previous_notes) == 0 and hardware_output.current_state != path_node.state:
                    print("preemptive move")
                    hardware_output.set_state(path_node.state, blocking=False)

                print(path_node)

                move_time = time() - start_time
                sleep(max(path_node.duration - move_time, 0))
                start_time = time()

                # play_node makes sure we have stopped moving
                print("play node", path_node)
                hardware_output.play_node(path_node)

                if midi_output:
                    print("midi out")
                    midi_offset = time() - last_midi - path_node.msg_duration
                    midi_output.send_timed(path_node.midi_messages, Conductor.should_continue_playing, starting_position=midi_offset)
                    last_midi = time()

        finally:
            print("End")
            if midi_output:
                midi_output.reset()
            Conductor.SONG_PLAYING = False
            on_complete_function()
            if hardware_output:
                hardware_output.go_to_safe_state()

    @staticmethod
    def stop_song():
        if Conductor.CONTINUE_PLAYING and Conductor.SONG_PLAYING:
            print("Stopping...")
            Conductor.CONTINUE_PLAYING = False
            while Conductor.SONG_PLAYING:
                print("Waiting for stop")
                sleep(0.1)

    @staticmethod
    def pause():
        if Conductor.CONTINUE_PLAYING:
            Conductor.PAUSE_PLAYBACK = True

    @staticmethod
    def resume():
        Conductor.PAUSE_PLAYBACK = False

    @staticmethod
    def play_song_async(*args, **kwargs):
        t = Thread(target=Conductor.play_song, args=args, kwargs=kwargs)
        t.start()

    @staticmethod
    def get_guitar(emulated=False, midi_device=None):
        if emulated:
            if not Conductor.EMULATED_GUITAR:
                Conductor.EMULATED_GUITAR = Pi.hardware.Guitar(arduino_address=16,
                                                               midi_device=midi_device,
                                                               emulate_hardware=True)
            return Conductor.EMULATED_GUITAR
        else:
            if not Conductor.HARDWARE_GUITAR:
                Conductor.HARDWARE_GUITAR = Pi.hardware.Guitar(arduino_address=16,
                                                               midi_device=midi_device,
                                                               emulate_hardware=False)
            return Conductor.HARDWARE_GUITAR

    @staticmethod
    def interactive(emulated=False):
        midi_output_name = mido.get_output_names()[0]
        print(midi_output_name)
        d = Pi.hardware.MidiDevice(pidev.Arduino(pidev.SerialMaster(), 16))
        g = Conductor.get_guitar(emulated=emulated, midi_device=d if emulated else None)
        while True:
            name = input("Song? ")
            if name == "":
                break
            else:
                try:
                    Conductor.play_song_async(midi_filename=name, hardware_output=g, midi_output=d)
                    input("Press enter to stop")
                    Conductor.stop_song()
                finally:
                    g.go_to_safe_state()
                    d.reset()

    @staticmethod
    def play_all(emulated=True):
        midi_output_name = mido.get_output_names()[0]

        files = os.listdir("../MidiFiles")
        midi_files = sorted(filter(lambda file: file.endswith(".midi") or file.endswith(".mid"), files))

        d = Pi.hardware.MidiDevice(pidev.Arduino(pidev.SerialMaster(), 16))
        g = Conductor.get_guitar(emulated=emulated, midi_device=d)
        SongCache.cache_all()

        for midi_file in midi_files:
            try:
                Conductor.play_song(midi_filename=midi_file, hardware_output=g, midi_output=d)
                # input("Press enter to continue to next song")
                Conductor.stop_song()
            finally:
                g.go_to_safe_state()
                d.reset()

    @staticmethod
    def get_active_guitar_info():
        g = Conductor.ACTIVE_GUITAR
        if g is None:
            raise ConductorException("Unable to get info on guitar before it has been created")
        return {
            "motor_position": g.motor.get_pos(),
            "last_values": g.current_pistons
        }


if __name__ == '__main__':
    SongCache.cache_all()

