import itertools
import math
import os

from threading import Thread

os.environ["DISPLAY"] = ":0.0"
from collections import namedtuple
from time import sleep, time

import mido
import networkx
from music21.chord import Chord
from music21.pitch import Pitch

from Pi.hardware import Guitar, Note, Position

import logging

log = logging.Logger("Conductor", logging.DEBUG)

COMMAND_ON = 1
COMMAND_OFF = 0
MidiMessage = namedtuple("MidiMessage", ["note", "command", "duration"])


class StandardizedMidiFile:
    """
    This class turns MIDI files into a consistent format:
     - Time is in seconds
     - Command alone describes on/off behaviour
    """
    def __init__(self, file_name):
        self.file_name = file_name
        self.raw_midi = mido.MidiFile(self.file_name)
        self.messages = []
        self.process()

        # statistics
        self.notes = None
        self.min_note = None
        self.max_note = None
        self.update_note_stats()

    def process(self):
        tempo = 500000  # default MIDI tempo
        ticks_per_beat = self.raw_midi.ticks_per_beat
        # we only play the last track
        try:
            track = mido.merge_tracks(self.raw_midi.tracks)
        except TypeError:
            track = self.raw_midi.tracks[-1]

        has_note = False

        for msg in track:
            duration = tempo * msg.time / ticks_per_beat / 1000000  # in seconds
            if msg.type == "set_tempo":
                tempo = msg.tempo
            # sometimes midi files use note_on with velocity set to 0 to signal note_off...
            elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                self.messages.append(MidiMessage(msg.note, COMMAND_OFF,  duration if has_note else 0))
                has_note = True
            elif msg.type == "note_on":
                self.messages.append(MidiMessage(msg.note, COMMAND_ON, duration if has_note else 0))
                has_note = True
            else:
                try:
                    log.warning("Unrecognized msg: " + str(msg))
                except AttributeError:
                    log.warning("Unprintable message")

    def update_note_stats(self):
        self.notes = [message.note for message in self.messages]
        self.min_note = min(self.notes)
        self.max_note = max(self.notes)

    def shift_messages(self, offset):
        new_messages = []
        for m in self.messages:
            new_messages.append(MidiMessage(m.note + offset, m.command, m.duration))
        self.messages = new_messages
        self.update_note_stats()

    def get_notes_preserving_lower(self, min_, max_, octave=Note.NOTES_IN_OCTAVE):
        octave_asymmetry = 0

        while self.max_note > max_:
            self.shift_messages(-Note.NOTES_IN_OCTAVE)

        while self.min_note < min_:
            self.shift_messages(Note.NOTES_IN_OCTAVE)

        new_messages = []
        for m in self.messages:
            n = m.note
            while n and n > max_:
                n -= octave
                octave_asymmetry += 1
            new_messages.append(MidiMessage(n, m.command, m.duration))

        return new_messages, octave_asymmetry

    def get_notes_preserving_upper(self, min_, max_, octave=Note.NOTES_IN_OCTAVE):
        octave_asymmetry = 0

        while self.min_note < min_:
            self.shift_messages(Note.NOTES_IN_OCTAVE)

        while self.max_note > max_:
            self.shift_messages(-Note.NOTES_IN_OCTAVE)

        new_messages = []
        for m in self.messages:
            n = m.note
            while n and n < min_:
                n += octave
                octave_asymmetry += 1
            new_messages.append(MidiMessage(n, m.command, m.duration))

        return new_messages, octave_asymmetry

    def fit_between(self, min_, max_, shift_override=None):

        if shift_override == "lower":
            log.info("Shifter override: LOWER")
            self.messages = self.get_notes_preserving_lower(min_, max_)[0]
        elif shift_override == "upper":
            log.info("Shifter override: UPPER")
            self.messages = self.get_notes_preserving_upper(min_, max_)[0]
        else:
            p_l = self.get_notes_preserving_lower(min_, max_)
            p_u = self.get_notes_preserving_upper(min_, max_)

            if p_l[1] < p_u[1]:
                log.info("Shifter decided lower: {} vs {}".format(p_l[1], p_u[1]))
                self.messages = p_l[0]
            else:
                log.info("Shifter decided upper: {} vs {}".format(p_l[1], p_u[1]))
                self.messages = p_u[0]


class ConductorException(RuntimeError):
    pass


class Song:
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

    def play(self, mirror_to=None, send_to=None, duration_limit=math.inf):
        try:
            path = self.path()
            log.info("Playing...")
            notes_on = []
            output = None
            if mirror_to:
                output = mirror_to
            elif send_to:
                output = send_to
            if path:
                # input("Alexa play " + self.file_name)
                start_time = time()
                for path_node in path:
                    duration_limit -= path_node.frame.duration
                    log.info(path_node)
                    move_time = time() - start_time
                    # moves and fires pistons
                    sleep(max(path_node.frame.duration - move_time, 0))
                    start_time = time()

                    if send_to is None:
                        self.guitar.set_positions(path_node.positions)
                    if output:
                        current_notes = [n.note for n in path_node.frame.all_notes()]
                        for note in notes_on:
                            if note not in current_notes:
                                output.send(mido.messages.Message("note_off", note=note))
                        for note in current_notes:
                            if note not in notes_on:
                                output.send(mido.messages.Message("note_on", note=note))
                        notes_on = current_notes
                    if len(path_node.positions) == 0 and path.index(path_node) + 1 < len(path):
                        next_node = path[path.index(path_node) + 1]
                        if len(next_node.positions) > 0:
                            self.guitar.go_to_fret(next_node.fret)

                    if self.stop or duration_limit <= 0:
                        log.info("Stopped")
                        return
        finally:
            self.guitar.go_to_fret(4)

    def play_async(self, **kwargs):
        t = Thread(target=self.play, kwargs=kwargs)
        t.start()


if __name__ == "__main__":
    g = Guitar(15, play_mode=Guitar.PLAY_MODE_HAMMER, emulate_hardware=False)

    try:
        while True:
            i = input("Song? ")
            if i == "":
                break
            try:
                s = Song({"file_name": "../MidiFiles/" + i, "shift_override": input("Override shifter and preserve which notes? (upper or lower)")}, g)
                s.play_async()
                input("Press enter to stop")
                s.stop = True
            except KeyboardInterrupt:
                continue
            except FileNotFoundError:
                continue
    finally:
        g.go_to_fret(4)
