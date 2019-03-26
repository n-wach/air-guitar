import logging
import math
import os
import pickle
from threading import Thread
from time import sleep, time

import mido

import Pi.composing
import Pi.hardware

log = logging.Logger("Conductor", logging.DEBUG)


"""
Parse MIDI File into standardized list of MidiMessages
Iterate through MidiMessages and arrange into Frames
For each frame, for each note, determine all the places it can be played on the Guitar (here we account for play_mode).
For each frame, determine all frets that can play all notes (save as a list of FretNodes).
Convert list of FretNodes into a networkx Graph
Connect FretNodes between Frames that are "compatible":
    - same fret OR contains only notes that can be played anywhere (open strings on PLAY_MODE_STRUM)
Assigned weights between FretNodes based on estimated travel time. TODO: actually calculate and save times
Add start and end nodes, connecting them to all FretNodes on first and last frames respectively
Call networkx.dijkstra_path with our graph and start/end nodes. This returns the path with minimum total travel time
We run through this list, sending the FretNodes to the Guitar to be played.
"""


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
        self.state = tabulation.state


class SongCache:
    ENABLE_CACHE = False

    CACHE_VERSION = "1.2.1"
    CACHE_PATH_PREFIX = "../Paths/"
    LASTEST_CACHE = CACHE_PATH_PREFIX + "v{}".format(CACHE_VERSION)

    @staticmethod
    def fetch_path(midi_filename, guitar, version=CACHE_VERSION):
        if SongCache.ENABLE_CACHE and not os.path.exists(SongCache.LASTEST_CACHE):
            os.makedirs(SongCache.LASTEST_CACHE)

        song_name = midi_filename.split(".")[0]
        print(song_name, midi_filename)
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
        frames = Pi.composing.Framer.generate_frames_from_midi(midi, guitar)
        song = Pi.composing.Song(frames)
        return song.get_path(guitar)

    @staticmethod
    def populate_cache(midi_filenames, guitar):
        for midi_filename in midi_filenames:
            print("Caching " + midi_filename)
            SongCache.fetch_path(midi_filename, guitar)

    @staticmethod
    def cache_all(guitar):
        files = os.listdir("../MidiFiles")
        midi_files = filter(lambda file: file.endswith(".midi") or file.endswith(".mid"), files)
        SongCache.populate_cache(midi_files, guitar)


class Conductor:
    CONTINUE_PLAYING = True
    PAUSE_PLAYBACK = False
    SONG_PLAYING = False

    HARDWARE_GUITAR = None
    EMULATED_GUITAR = None

    ACTIVE_GUITAR = None

    @staticmethod
    def play_song(midi_filename, hardware_output=None, midi_output=None, duration_limit=math.inf):
        try:
            Conductor.stop_song()
            Conductor.CONTINUE_PLAYING = True
            Conductor.SONG_PLAYING = True
            Conductor.PAUSE_PLAYBACK = False
            Conductor.ACTIVE_GUITAR = hardware_output

            log.info("Fetching path...")

            # just emulate guitar if we aren't given an output
            if not hardware_output:
                hardware_output = Conductor.get_guitar(True)

            path = SongCache.fetch_path(midi_filename, hardware_output)
            log.info("Playing...")
            time_remaining = duration_limit
            start_time = time()

            for path_node in path:
                time_remaining -= path_node.duration
                log.info(path_node)
                if midi_output:
                    for msg in path_node.midi_messages:
                        print(msg)
                        if not Conductor.CONTINUE_PLAYING or time_remaining <= 0:
                            log.info("Stopped")
                            return

                        while Conductor.PAUSE_PLAYBACK:
                            sleep(0.1)

                        sleep(msg.time)
                        midi_output.send(msg)

                move_time = time() - start_time
                sleep(max(path_node.duration - move_time, 0))
                if not Conductor.CONTINUE_PLAYING or time_remaining <= 0:
                    log.info("Stopped")
                    return

                while Conductor.PAUSE_PLAYBACK:
                    sleep(0.1)

                start_time = time()

                if hardware_output:
                    hardware_output.play_node(path_node)

                    # start moving immediately if nothing is being played
                    next_index = path.index(path_node) + 1
                    if len(path_node.notes) == 0 and next_index < len(path):
                        next_node = path[next_index]
                        hardware_output.set_state(next_node.state)

        finally:
            print("End")
            Conductor.SONG_PLAYING = False
            if hardware_output:
                hardware_output.go_to_safe_state()

    @staticmethod
    def stop_song():
        Conductor.CONTINUE_PLAYING = False
        while Conductor.SONG_PLAYING:
            sleep(0.1)

    @staticmethod
    def pause():
        Conductor.PAUSE_PLAYBACK = True

    @staticmethod
    def resume():
        Conductor.PAUSE_PLAYBACK = False

    @staticmethod
    def play_song_async(**kwargs):
        t = Thread(target=Conductor.play_song, kwargs=kwargs)
        t.start()

    @staticmethod
    def get_guitar(emulated=False, midi_device=None):
        if emulated:
            if not Conductor.EMULATED_GUITAR:
                if midi_device is None:
                    midi_output_name = mido.get_output_names()[0]
                    midi_device = mido.open_output(midi_output_name)
                Conductor.EMULATED_GUITAR = Pi.hardware.Guitar(15,
                                                               midi_device=midi_device,
                                                               emulate_hardware=True)
            return Conductor.EMULATED_GUITAR
        else:
            if not Conductor.HARDWARE_GUITAR:
                Conductor.HARDWARE_GUITAR = Pi.hardware.Guitar(15,
                                                               emulate_hardware=False)
            return Conductor.HARDWARE_GUITAR

    @staticmethod
    def interactive(emulated=False):
        midi_output_name = mido.get_output_names()[0]
        print(midi_output_name)
        with mido.open_output(midi_output_name) as o:
            g = Conductor.get_guitar(emulated=emulated, midi_device=o if emulated else None)
            while True:
                name = input("Song? ")
                if name == "":
                    break
                else:
                    try:
                        Conductor.play_song_async(midi_filename=name, hardware_output=g, midi_output=o)
                        input("Press enter to stop")
                        Conductor.stop_song()
                    finally:
                        g.go_to_safe_state()

    @staticmethod
    def play_all(emulated=True):
        midi_output_name = mido.get_output_names()[0]

        files = os.listdir("../MidiFiles")
        midi_files = filter(lambda file: file.endswith(".midi") or file.endswith(".mid"), files)

        with mido.open_output(midi_output_name) as o:
            g = Conductor.get_guitar(emulated=emulated, midi_device=o if emulated else None)
            SongCache.cache_all(g)

            for midi_file in midi_files:
                try:
                    Conductor.play_song_async(midi_filename=midi_file, hardware_output=g, midi_output=o)
                    input("Press enter to continue to next song")
                    Conductor.stop_song()
                finally:
                    g.go_to_safe_state()


    @staticmethod
    def get_active_guitar_info():
        g = Conductor.ACTIVE_GUITAR
        if g is None:
            raise ConductorException("Unable to get info on guitar before it has been created")
        return {
            "motor_position": g.stepper.get_pos(),
            "last_values": g.last_values
        }


if __name__ == '__main__':
    while input("DO NOT RUN THIS WITH REAL HARDWARE!!!") != "okay":
        pass
    Conductor.interactive(emulated=True)
