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

from Pi.Guitar import Guitar, Note, Position

import logging

log = logging.Logger("Conductor", logging.DEBUG)

COMMAND_ON = 1
COMMAND_OFF = 0
MidiMessage = namedtuple("MidiMessage", ["note", "command", "duration"])


class FretNode:
    """
    Represents a Fret that can play the Notes in a Frame
    Used for pathfinding
    """
    new_id = 1

    def __init__(self, frame, graph, fret, positions):
        self.frame = frame
        self.graph = graph
        self.fret = fret
        self.positions = positions
        self.id = FretNode.new_id
        self.connected_to = []
        self.graph.add_node(self)
        FretNode.new_id += 1

    def connect_to(self, nxt, timing_data):
        time = timing_data[self.fret][nxt.fret]
        log.debug("From {} to {} takes {}".format(self.fret, nxt.fret, time))
        self.graph.add_edge(self, nxt, weight=time ** 3)

    def __hash__(self):
        return self.id

    def __eq__(self, other):
        return isinstance(other, FretNode) and self.id == other.id

    def __repr__(self):
        return "FretNode(fret={}, positions={}, frame={})".format(self.fret, self.positions, self.frame)


class Frame:
    def __init__(self, graph, song, delay=0, previous=None):
        self.duration = delay
        self.song = song
        self.start_time = 0
        self.end_time = 0
        self.sustained_notes = []  # these are already being played
        self.rising_notes = []  # this is the first frame where these are being played
        self.previous = previous
        self.fret_nodes = []
        self.graph = graph
        self.next = None
        if previous is not None:
            self.start_time = previous.end_time
            # constants becomes union of all previous messages
            self.sustained_notes = previous.all_notes()

    def append_note(self, note):
        # if note in self.sustained_notes:
        #     self.sustained_notes.remove(note)
        # if note not in self.rising_notes:
        self.rising_notes.append(note)

    def remove_note(self, note):
        if note in self.sustained_notes:
            self.sustained_notes.remove(note)
        else:
            if note in self.rising_notes:
                self.rising_notes.remove(note)

        if self.next and note in self.next.all_notes():
            self.next.remove_note(note)

    def all_notes(self):
        return self.sustained_notes + self.rising_notes

    def generate_current_frets(self):
        """
        populate self.fret_nodes with all places where we can play the frame's notes
        """
        ways = self.ways_to_play_notes(self.all_notes())

        if len(ways) == 0:
            if len(self.all_notes()) <= 1:
                self.sustained_notes = []
                self.rising_notes = []
                self.generate_current_frets()
                return
            else:
                self.simplify()
                self.generate_current_frets()
                return

        if self.previous:
            previous_frets = [node.fret for node in self.previous.fret_nodes]
            for node in ways:
                if node.fret not in previous_frets:
                    pass
        p = len(ways)
        if p == 0:
            pass

        self.fret_nodes = ways

    def simplify(self):

        chord_pitches = []

        # add all notes but the top pitch to our chord to be analyzed because the top pitch is probably the melody
        for pitch in self.all_notes():
            chord_pitches.append(Pitch(Note.NOTES[pitch.note]))

        # removing top pitch
        # can use min(array of notes)
        top_pitch = max(chord_pitches)
        chord_pitches.remove(top_pitch)

        chord_pitches = set(chord_pitches)
        chord = Chord(chord_pitches)

        # first step for simplifying is removing duplicate notes. that's what the next block of code does
        new_chord = chord.removeRedundantPitchClasses(inPlace=False).removeRedundantPitches(inPlace=False)
        if chord_pitches != set(new_chord.pitches):
            self.change_frame_notes_to_chord_and_melody(new_chord, top_pitch)
            return

        # second step is to move every pitch besides the bass pitch to within an octave above the bass pitch
        # at this point, there are no redundant notes in the chord. Otherwise, this method would have already returned.

        new_chord = self.move_pitches_to_octave_above_bass(chord)
        if chord_pitches != set(new_chord.pitches):
            self.change_frame_notes_to_chord_and_melody(new_chord, top_pitch)
            return

        # third step is to deal with funky chords that the aren't really very analyzable, and so will actually be
        # by the fourth step. I do this before the fourth step because the funky notes are less important than the core
        # notes of the chord that music21 can analyze.

        new_chord = self.remove_funky_notes_from_chord(chord)
        if chord_pitches != set(new_chord.pitches):
            self.change_frame_notes_to_chord_and_melody(new_chord, top_pitch)
            return

        # fourth step is to remove the least musically important unique pitch.

        new_chord = self.remove_least_important_note(chord)
        if chord_pitches != set(new_chord.pitches):
            self.change_frame_notes_to_chord_and_melody(new_chord, top_pitch)
            return

        # tried to simplify a frame with only one pitch, which is the melody pitch that was excluded in the beginning
        if len(chord_pitches) == 0:
            self.remove_note(self.all_notes()[0])
        else:
            raise ConductorException("Couldn't simplify further. Maybe tried to simplify one pitch frame?")

    def change_frame_notes_to_chord_and_melody(self, chord, melody_note):
        # in order to preserve the accuracy of the sustained_notes and rising_notes lists, we can only remove notes,
        # not add them.

        new_notes = []
        for pitch in chord.pitches:
            new_notes.append(pitch.nameWithOctave)
        new_notes.append(melody_note.nameWithOctave)

        old_notes = []
        for note in self.all_notes():
            old_notes.append(Note.NOTES[note.note])

        for note in old_notes:
            if note not in new_notes:
                self.remove_note(Note(Pitch(note).midi, self.song.guitar.play_mode))

    @staticmethod
    def chords_are_equal(c1, c2):
        # also requires order that pitches are in the same order in both chords
        if len(c1) != len(c2):
            return False
        for i in range(0, len(c1.pitches)):
            if c1.pitches[i] not in c2.pitches:
                return False
        return True

    @staticmethod
    def move_pitches_to_octave_above_bass(input_chord):
        bass_pitch = input_chord.bass()

        for pitch in input_chord.pitches:
            pitch.octave = bass_pitch.octave
            if pitch < bass_pitch:
                pitch.octave += 1
        return input_chord

    @staticmethod
    def remove_funky_notes_from_chord(chord):
        normal_notes = []
        for i in range(1, 8):
            normal_note = chord.getChordStep(i)
            if normal_note is not None:
                normal_notes.append(normal_note)
        return Chord(normal_notes)

    @staticmethod
    def remove_least_important_note(chord):
        chord_steps_in_order_of_increasing_importance = [6, 2, 4, 7, 3, 5, 1]
        for c in chord_steps_in_order_of_increasing_importance:
            if chord.getChordStep(c) is not None:
                chord.remove(chord.getChordStep(c))
                return chord

    def ways_to_play_notes(self, notes):

        tabs = []
        if len(notes) == 0:
            # we can play nothing from anywhere on the guitar...
            for fret in Guitar.FRETS:
                fret_node = FretNode(self, self.graph, fret, [])
                tabs.append(fret_node)
            return tabs
        else:
            if self.previous:
                previous_frets = [fret_node.fret for fret_node in self.previous.fret_nodes]
            else:
                previous_frets = Guitar.FRETS

            # we can only play where we could play before
            for fret in previous_frets:
                for tab in self.tabs_for_fret(fret, notes):
                    fret_node = FretNode(self, self.graph, fret, tab)
                    tabs.append(fret_node)

            return tabs

    def tabs_for_fret(self, fret, notes):
        playable_positions = []
        for note in notes:
            positions = []
            for position in note.positions:
                if position.fret == -1 or position.fret == fret:
                    positions.append(position)
            if len(positions) == 0:
                return []
            playable_positions.append(positions)

        possible_tabs = itertools.product(*playable_positions)
        good = []
        for tab in possible_tabs:
            if self.can_play_tab(tab):
                good.append(tab)
        return good

    def can_play_tab(self, tab):
        strings = [0] * Guitar.NUM_STRINGS

        # given tab on same fret, we need to test strings do not collide
        for p in tab:
            if (p.fret, p.row, p.string) in [
                (1, 2, 5), (1, 2, 4), (1, 2, 3),
                (2, 2, 5), (2, 2, 4), (2, 2, 3),
                (3, 2, 3), (3, 2, 4), (3, 2, 5)]:
                return False
            strings[p.string] += 1
        return max(strings) < 2

    def finalize(self, nxt):
        """
        All notes have been added.  Save following Frame and figure out times
        """
        self.next = nxt
        self.end_time = self.start_time + self.duration
        notes = self.all_notes()
        for note in set(notes):
            while self.all_notes().count(note) > 1:
                self.remove_note(note)

    def __str__(self):
        return "Frame(rising={}, sustained={}, duration={})".format(self.rising_notes, self.sustained_notes,
                                                                    self.duration)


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
                self.messages.append(MidiMessage(msg.note, COMMAND_OFF, duration if has_note else 0))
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
    CACHE = {}

    def __init__(self, song_def, guitar):
        self.file_name = song_def["file_name"]
        self.shift_override = song_def.get("shift_override", None)
        self.guitar = guitar
        self.play_mode = guitar.play_mode
        self._path = None
        self.stop = False

        if self.file_name in Song.CACHE.keys():
            self._path = Song.CACHE[self.file_name]._path
        else:
            self._path = None
            log.info("Reading file...")
            self.midi = StandardizedMidiFile(self.file_name)
            self.midi.fit_between(Guitar.MIN_NOTE - (1 if guitar.play_mode == Guitar.PLAY_MODE_STRUM else 0),
                                  Guitar.MAX_NOTE, shift_override=self.shift_override)

            self.graph = networkx.DiGraph()

            # generate frames
            self.first_node = "track_start"
            self.graph.add_node(self.first_node)
            self.last_node = "track_end"
            self.graph.add_node(self.last_node)
            first_frame = Frame(self.graph, self)
            self.frames = [first_frame]
            self.new_frame(0)

            log.info("Framing...")
            for message in self.midi.messages:
                self.frame_message(message)

            log.info("Framed {} messages!".format(len(self.frames)))

    def frame_message(self, message):
        note = Note(message.note, self.play_mode)

        if len(self.frames[-1].sustained_notes) == 0:
            self.new_frame(max(message.duration, 0.04))
        elif message.duration > 0:
            self.new_frame(max(message.duration, 0.04))

        if message.command == COMMAND_ON:
            self.frames[-1].append_note(note)
        elif message.command == COMMAND_OFF:
            self.frames[-1].remove_note(note)

    def empty_frame(self):
        last_frame = self.frames[-1]
        new = Frame(self.graph, self, 0, last_frame)
        last_frame.finalize(new)
        new.rising_notes = []
        new.sustained_notes = []
        self.frames.append(new)

    def new_frame(self, delta_time):
        last_frame = self.frames[-1]
        new = Frame(self.graph, self, delta_time, last_frame)
        last_frame.finalize(new)
        self.frames.append(new)

    def prepare(self):
        log.info("Generating FretNodes...")
        # generate frets
        for frame in self.frames:
            frame.generate_current_frets()

        log.info("Fetching timing data...")
        timing_data = Guitar.TIMING_DATA

        log.info("Adding edges...")
        # connect
        for frame in self.frames:
            previous = frame.previous
            for node in frame.fret_nodes:
                if previous is None:
                    # first node:
                    self.graph.add_edge(self.first_node, node, weight=1)
                else:
                    for previous_node in previous.fret_nodes:
                        if node.fret == previous_node.fret or len(frame.sustained_notes) == 0:
                            previous_node.connect_to(node, timing_data)

        for node in self.frames[-1].fret_nodes:
            self.graph.add_edge(node, self.last_node, weight=1)

        # networkx.draw_shell(self.graph)
        # plt.show()
        # input("Press enter to stop looking at graphs like a nerd")

    def path(self):
        if not self._path:
            log.info("Pathing...")
            self.prepare()
            good = False
            last_frame = len(self.frames) - 1
            while not good:
                try:
                    self._path = networkx.dijkstra_path(self.graph, self.first_node, self.last_node)[1:-1]
                    good = True
                except Exception as e:
                    log.error("Path failed! Removing last node")
                    log.error(e)
                    good = False
                    self.last_node = "frame " + str(last_frame)
                    self.graph.add_node(self.last_node)
                    for node in self.frames[last_frame].fret_nodes:
                        self.graph.add_edge(node, self.last_node)
                    last_frame -= 1

            for path_node in self._path:
                if len(path_node.positions) > 0:
                    if path_node.positions[0].fret == -1:
                        p = path_node.positions[0]
                        path_node.positions[0] = Position(fret=path_node.fret,
                                                          string=p.string,
                                                          row=p.row,
                                                          note=p.note)
            Song.CACHE[self.file_name] = self

        return self._path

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
                                m = mido.messages.Message("note_off", note=note)
                        for note in current_notes:
                            if note not in notes_on:
                                m = mido.messages.Message("note_on", note=note)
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
    g = Guitar(16, play_mode=Guitar.PLAY_MODE_HAMMER, emulate_hardware=False)
    try:
        while True:
            i = input("Song? ")
            if i == "":
                break
            try:
                s = Song({"file_name": "../MidiFiles/" + i,
                          "shift_override": input("Override shifter and preserve which notes? (upper or lower)")}, g)
                s.play_async()
                input("Press enter to stop")
                s.stop = True
            except KeyboardInterrupt:
                continue
            except FileNotFoundError:
                continue
    finally:
        g.go_to_fret(4)
