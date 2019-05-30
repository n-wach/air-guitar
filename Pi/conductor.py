import logging
import os
import pickle
from threading import Thread, Event
from time import sleep, time

import mido
import pidev

import Pi.composing
import Pi.hardware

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
    def fetch_path(midi_filename, guitar=None, version=CACHE_VERSION):
        if SongCache.ENABLE_CACHE and not os.path.exists(SongCache.LASTEST_CACHE):
            os.makedirs(SongCache.LASTEST_CACHE)

        song_name = midi_filename.split("/")[-1].split(".")[-2]
        print("Fetching path", song_name)
        cached_path = "../Paths/v{}/{}.path".format(version, song_name)

        if guitar is None:
            guitar = Conductor.ACTIVE_GUITAR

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
    HARDWARE_GUITAR = None
    EMULATED_GUITAR = None

    ACTIVE_GUITAR = None
    ACTIVE_MIDI_OUT = None

    SHOULD_PAUSE = Event()
    SHOULD_RESUME = Event()
    IS_PAUSED = Event()
    USE_SYNTH = True
    CURRENT_PATH = None
    CURRENT_NODE_INDEX = 0
    CURRENT_MIDI_INDEX = 0
    ON_COMPLETE = None

    SONG_TIME = 0

    START_TS = time()
    LAST_MIDI_TS = time()

    @staticmethod
    def set_use_synth(use_synth):
        if not use_synth and Conductor.USE_SYNTH and Conductor.ACTIVE_MIDI_OUT:
            if Conductor.IS_PAUSED.is_set():
                Conductor.ACTIVE_MIDI_OUT.all_off()
            else:
                Conductor.pause()
                Conductor.ACTIVE_MIDI_OUT.all_off()
                Conductor.resume()
        Conductor.USE_SYNTH = use_synth

    @staticmethod
    def play_song(path):
        Conductor.pause()
        Conductor.CURRENT_NODE_INDEX = 0
        Conductor.CURRENT_PATH = path
        Conductor.START_TS = time()
        Conductor.LAST_MIDI_TS = time()
        Conductor.SONG_TIME = 0
        Conductor.resume()

    @staticmethod
    def stop_song():
        Conductor.pause()
        Conductor.CURRENT_NODE_INDEX = 0
        Conductor.CURRENT_PATH = None

    @staticmethod
    def pause():
        Conductor.SHOULD_RESUME.clear()
        Conductor.SHOULD_PAUSE.set()
        Conductor.IS_PAUSED.wait()

    @staticmethod
    def resume():
        Conductor.SHOULD_PAUSE.clear()
        Conductor.SHOULD_RESUME.set()

    @staticmethod
    def seek_time(t):
        if Conductor.CURRENT_PATH is None:
            return
        if not Conductor.IS_PAUSED.is_set():
            return
        node_index = 0
        tot = 0
        for i, node in enumerate(Conductor.CURRENT_PATH):
            tot += node.duration
            if tot < t:
                node_index = i
            else:
                break

        midi_index = 0
        for i, message in enumerate(Conductor.CURRENT_PATH[node_index].midi_messages):
            tot += message.time
            if tot < t:
                midi_index = i
            else:
                break
        Conductor.SONG_TIME = tot
        Conductor.CURRENT_NODE_INDEX = node_index
        Conductor.CURRENT_MIDI_INDEX = midi_index

    @staticmethod
    def start_play_thread():
        t = Thread(target=Conductor.play_thread)
        t.start()

    @staticmethod
    def play_thread():
        try:
            while True:
                if Conductor.SHOULD_PAUSE.is_set():
                    if Conductor.ACTIVE_MIDI_OUT:
                        Conductor.ACTIVE_MIDI_OUT.all_off()
                    Conductor.IS_PAUSED.set()
                    Conductor.SHOULD_RESUME.wait()
                    Conductor.IS_PAUSED.clear()

                if Conductor.CURRENT_PATH is None:
                    if Conductor.ACTIVE_MIDI_OUT:
                        Conductor.ACTIVE_MIDI_OUT.reset()
                    Conductor.ACTIVE_GUITAR.go_to_safe_state()
                    Conductor.SHOULD_PAUSE.set()
                    continue

                if Conductor.CURRENT_NODE_INDEX == len(Conductor.CURRENT_PATH):
                    print("End of Path")
                    if Conductor.ACTIVE_MIDI_OUT:
                        Conductor.ACTIVE_MIDI_OUT.reset()
                    Conductor.ACTIVE_GUITAR.go_to_safe_state()
                    Conductor.ON_COMPLETE()
                    Conductor.SHOULD_PAUSE.set()
                    continue

                current_node = Conductor.CURRENT_PATH[Conductor.CURRENT_NODE_INDEX]

                # start moving immediately if nothing is being played
                if len(current_node.previous_notes) == 0 and Conductor.ACTIVE_GUITAR.current_state != current_node.state:
                    print("Preemptive move to", current_node.state)
                    Conductor.ACTIVE_GUITAR.set_state(current_node.state, blocking=False)

                move_time = time() - Conductor.START_TS
                sleep(max(current_node.duration - move_time, 0))
                Conductor.START_TS = time()

                Conductor.SONG_TIME += current_node.msg_duration

                # play_node makes sure we have stopped moving
                Conductor.ACTIVE_GUITAR.play_node(current_node)

                if Conductor.ACTIVE_MIDI_OUT:
                    midi_offset = time() - Conductor.LAST_MIDI_TS - current_node.msg_duration
                    start = time()
                    position = -midi_offset
                    buffer = []

                    for msg in current_node.midi_messages[Conductor.CURRENT_MIDI_INDEX:]:
                        if Conductor.SHOULD_PAUSE.is_set():
                            Conductor.CURRENT_MIDI_INDEX = 0
                            pause_time = time()
                            Conductor.ACTIVE_MIDI_OUT.all_off()
                            Conductor.IS_PAUSED.set()
                            Conductor.SHOULD_RESUME.wait()
                            Conductor.IS_PAUSED.clear()
                            pause_duration = time() - pause_time
                            start += pause_duration
                            break

                        position += msg.time
                        Conductor.SONG_TIME += msg.time

                        delay = max(0, (start + position) - time())

                        if delay > 0.02 and len(buffer) > 0:
                            Conductor.ACTIVE_MIDI_OUT.send_multiple(buffer)
                            # print(buffer)
                            buffer = []

                        sleep(delay)

                        if not isinstance(msg, mido.MetaMessage) and Conductor.USE_SYNTH:
                            buffer.append(msg)

                    if len(buffer) > 0:
                        Conductor.ACTIVE_MIDI_OUT.send_multiple(buffer)

                    Conductor.LAST_MIDI_TS = time()

                Conductor.CURRENT_NODE_INDEX += 1
        finally:
            if Conductor.ACTIVE_MIDI_OUT:
                Conductor.ACTIVE_MIDI_OUT.reset()
            Conductor.ACTIVE_GUITAR.go_to_safe_state()
            print("play_thread reset state")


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
        Conductor.ACTIVE_MIDI_OUT = Pi.hardware.MidiDevice(pidev.Arduino(pidev.SerialMaster(), 16))
        Conductor.ACTIVE_GUITAR = Conductor.get_guitar(emulated=emulated, midi_device=d if emulated else None)
        Conductor.start_play_thread()

        while True:
            name = input("Song? ")
            if name == "":
                break
            else:
                try:
                    Conductor.play_song(SongCache.fetch_path(name))
                    input("Press enter to stop")
                    Conductor.stop_song()
                finally:
                    Conductor.ACTIVE_GUITAR.go_to_safe_state()
                    Conductor.ACTIVE_MIDI_OUT.reset()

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
                # Conductor.play_thread(midi_filename=midi_file, hardware_output=g, midi_output=d)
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
    Conductor.interactive()

