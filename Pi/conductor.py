import logging
import math
import mido
import os
import pickle
from threading import Thread
from time import sleep, time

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
    """Simplification of Tabulation to avoid recursive objects"""
    def __init__(self, tabulation):
        frame = tabulation.frame
        self.notes = frame.all_notes
        self.previous_notes = frame.previous_frame.all_notes if frame.previous_frame else []
        self.duration = frame.duration
        self.positions = tabulation.positions
        self.fret = tabulation.fret


class SongCache:
    DISABLE_CACHE = False

    CACHE_VERSION = "jackisbad"
    CACHE_PATH_PREFIX = "../Paths/"
    LASTEST_CACHE = CACHE_PATH_PREFIX + "v{}".format(CACHE_VERSION)

    if not os.path.exists(LASTEST_CACHE):
        os.makedirs(LASTEST_CACHE)

    @staticmethod
    def fetch_path(midi_filename, guitar, version=CACHE_VERSION):
        song_name = midi_filename.split(".")[0]
        cached_path = "../Paths/v{}/{}.path_{}".format(version, song_name, guitar.play_mode)
        if os.path.exists(cached_path) and not SongCache.DISABLE_CACHE:
            # fetch from cache
            with open(cached_path, "rb") as file:
                return pickle.load(file)
        else:
            if version != SongCache.CACHE_VERSION:
                raise ConductorException("Path not found for version '{}'. Can only generate for current version".format(version))
            pathed_tabulations = SongCache.generate_path(midi_filename, guitar)

            path = []
            for tab in pathed_tabulations:
                if tab.frame.duration != 0:
                    path.append(PathNode(tab))
            if not SongCache.DISABLE_CACHE:
                with open(cached_path, "wb+") as file:
                    pickle.dump(path, file)

            return path

    @staticmethod
    def generate_path(midi_filename, guitar):
        midi = Pi.composing.StandardizedMidiSong("../MidiFiles/" + midi_filename)
        midi.fit_between(guitar.MIN_NOTE, guitar.MAX_NOTE)
        frames = Pi.composing.Framer.generate_frames_from_midi(midi)
        song = Pi.composing.Song(frames)
        return song.get_path(guitar)

    @staticmethod
    def populate_cache(midi_filenames, guitar):
        for midi_filename in midi_filenames:
            SongCache.fetch_path(midi_filename, guitar)


class Conductor:
    CONTINUE_PLAYING = True
    SONG_PLAYING = False
    PAUSED = False

    HARDWARE_GUITAR = None
    EMULATED_GUITAR = None

    ACTIVE_GUITAR = None

    @staticmethod
    def play_song(midi_filename, hardware_output=None, midi_output=None, duration_limit=math.inf):
        try:
            midi_output_name = mido.get_output_names()[0]
            o = mido.open_output(midi_output_name)
            if midi_output == None:
                midi_output = o
            Conductor.stop_song()
            Conductor.CONTINUE_PLAYING = True
            Conductor.SONG_PLAYING = True
            Conductor.PAUSED = False
            Conductor.ACTIVE_GUITAR = hardware_output

            log.info("Fetching path...")
            path = SongCache.fetch_path(midi_filename, hardware_output if hardware_output else Conductor.get_guitar(emulated=True))
            log.info("Playing...")
            time_remaining = duration_limit
            start_time = time()

            for path_node in path:

                if path_node.duration == 0:
                    continue
                time_remaining -= path_node.duration
                log.info(path_node)
                move_time = time() - start_time
                # moves and fires pistons
                sleep(max(path_node.duration - move_time, 0))
                while Conductor.PAUSED:
                    sleep(0.1)

                if not Conductor.CONTINUE_PLAYING or time_remaining <= 0:
                    log.info("Stopped")
                    return
                start_time = time()

                if midi_output:
                    current_notes = path_node.notes
                    previous_notes = path_node.previous_notes

                    for note in previous_notes:
                        if note not in current_notes:
                            midi_output.send(mido.messages.Message("note_off", note=int(note)))
                    for note in current_notes:
                        if note not in previous_notes:
                            midi_output.send(mido.messages.Message("note_on", note=int(note)))

                if hardware_output:
                    hardware_output.set_positions(path_node.positions)
                    index = path.index(path_node)
                    if len(path_node.positions) == 0 and index + 1 < len(path):
                        next_node = path[index + 1]
                        hardware_output.go_to_fret(next_node.fret)

        finally:
            print("End")
            Conductor.SONG_PLAYING = False
            if hardware_output:
                hardware_output.go_to_fret(4)
                if midi_output:
                    midi_output.close()

    @staticmethod
    def stop_song():
        Conductor.set_pause(False)
        Conductor.CONTINUE_PLAYING = False
        while Conductor.SONG_PLAYING:
            pass

    @staticmethod
    def set_pause(b):
        Conductor.PAUSED = b

    @staticmethod
    def play_song_async(*args, **kwargs):
        t = Thread(target=Conductor.play_song, args=args, kwargs=kwargs)
        t.start()

    @staticmethod
    def get_guitar(emulated=False):
        if emulated:
            if Conductor.EMULATED_GUITAR:
                return Conductor.EMULATED_GUITAR
            else:
                Conductor.EMULATED_GUITAR = Pi.hardware.Guitar(15, play_mode=Pi.hardware.Guitar.PLAY_MODE_HAMMER, emulate_hardware=True)
                return Conductor.EMULATED_GUITAR
        else:
            if Conductor.HARDWARE_GUITAR:
                return Conductor.HARDWARE_GUITAR
            else:
                Conductor.HARDWARE_GUITAR = Pi.hardware.Guitar(15, play_mode=Pi.hardware.Guitar.PLAY_MODE_HAMMER, emulate_hardware=False)
                return Conductor.HARDWARE_GUITAR

    @staticmethod
    def interactive(emulated=False):
        g = Conductor.get_guitar(emulated=emulated)
        midi_output_name = mido.get_output_names()[0]
        print(midi_output_name)
        with mido.open_output(midi_output_name) as o:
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
                        g.go_to_fret(4)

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
    Conductor.interactive()
