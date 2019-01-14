import itertools

import networkx
from music21.chord import Chord
from music21.pitch import Pitch

from Pi.conductor import ConductorException
from Pi.hardware import Guitar, Position
from Pi.new_conductor import StandardizedMidiSong


class Note:
    NOTES_IN_OCTAVE = 12
    NOTES = [
        "C-1", "C#-1", "D-1", "D#-1", "E-1", "F-1", "F#-1", "G-1", "G#-1", "A-1", "A#-1", "B-1",
        "C0", "C#0", "D0", "D#0", "E0", "F0", "F#0", "G0", "G#0", "A0", "A#0", "B0",
        "C1", "C#1", "D1", "D#1", "E1", "F1", "F#1", "G1", "G#1", "A1", "A#1", "B1",
        "C2", "C#2", "D2", "D#2", "E2", "F2", "F#2", "G2", "G#2", "A2", "A#2", "B2",
        "C3", "C#3", "D3", "D#3", "E3", "F3", "F#3", "G3", "G#3", "A3", "A#3", "B3",
        "C4", "C#4", "D4", "D#4", "E4", "F4", "F#4", "G4", "G#4", "A4", "A#4", "B4",
        "C5", "C#5", "D5", "D#5", "E5", "F5", "F#5", "G5", "G#5", "A5", "A#5", "B5",
        "C6", "C#6", "D6", "D#6", "E6", "F6", "F#6", "G6", "G#6", "A6", "A#6", "B6",
        "C7", "C#7", "D7", "D#7", "E7", "F7", "F#7", "G7", "G#7", "A7", "A#7", "B7",
        "C8", "C#8", "D8", "D#8", "E8", "F8", "F#8", "G8", "G#8", "A8", "A#8", "B8",
        "C9", "C#9", "D9", "D#9", "E9", "F9", "F#9", "G9", "G#9", "A9", "A#9", "B9",
    ]

    def __init__(self, note):
        self.note = note

    def __hash__(self):
        return self.note

    def __repr__(self):
        return "<{}>".format(Note.NOTES[self.note])

    def __lt__(self, other):
        return self.note.__lt__(other.note)

    def __le__(self, other):
        return self.note.__le__(other.note)

    def __eq__(self, other):
        return isinstance(other, Note) and self.note == other.note

    def __ge__(self, other):
        return self.note.__ge__(other.note)

    def __gt__(self, other):
        return self.note.__gt__(other.note)

class Simplifier:
    @staticmethod
    def simplify_frame(frame):
        chord_pitches = []

        # add all notes but the top pitch to our chord to be analyzed because the top pitch is probably the melody
        for pitch in frame.all_notes():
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
            Simplifier.change_frame_notes_to_chord_and_melody(frame, new_chord, top_pitch)
            return

        # second step is to move every pitch besides the bass pitch to within an octave above the bass pitch
        # at this point, there are no redundant notes in the chord. Otherwise, this method would have already returned.

        new_chord = Simplifier.move_pitches_to_octave_above_bass(chord)
        if chord_pitches != set(new_chord.pitches):
            Simplifier.change_frame_notes_to_chord_and_melody(frame, new_chord, top_pitch)
            return

        # third step is to deal with funky chords that the aren't really very analyzable, and so will actually be
        # by the fourth step. I do this before the fourth step because the funky notes are less important than the core
        # notes of the chord that music21 can analyze.

        new_chord = Simplifier.remove_funky_notes_from_chord(chord)
        if chord_pitches != set(new_chord.pitches):
            Simplifier.change_frame_notes_to_chord_and_melody(frame, new_chord, top_pitch)
            return

        # fourth step is to remove the least musically important unique pitch.

        new_chord = Simplifier.remove_least_important_note(chord)
        if chord_pitches != set(new_chord.pitches):
            Simplifier.change_frame_notes_to_chord_and_melody(frame, new_chord, top_pitch)
            return

        # tried to simplify a frame with only one pitch, which is the melody pitch that was excluded in the beginning
        raise ConductorException("Couldn't simplify further. Is the highest note not playable?")

    @staticmethod
    def change_frame_notes_to_chord_and_melody(frame, chord, melody_note):
        # in order to preserve the accuracy of the sustained_notes and rising_notes lists, we can only remove notes,
        # not add them.

        new_notes = []
        for pitch in chord.pitches:
            new_notes.append(pitch.nameWithOctave)
        new_notes.append(melody_note.nameWithOctave)

        old_notes = []
        for note in frame.all_notes:
            old_notes.append(Note.NOTES[note.note])

        for note in old_notes:
            if note not in new_notes:
                frame.end_note(Note(Pitch(note).midi))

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


class Frame:
    def __init__(self, duration=0, previous_frame=None):
        self.duration = duration
        self.previous_frame = previous_frame
        self.next_frame = None
        self.possible_tabs = []
        self.rising_notes = []
        self.sustained_notes = previous_frame.all_notes if previous_frame is not None else []

    def generate_tabs(self):
        self.possible_tabs = Tabulator.tabulate_frame(self)
        if len(self.possible_tabs) == 0:
            Simplifier.simplify_frame(self)
            self.generate_tabs()


    @property
    def all_notes(self):
        return self.sustained_notes + self.rising_notes

    def finalize(self, next_frame):
        self.next_frame = next_frame

    def start_note(self, note):
        self.rising_notes.append(note)

    def end_note(self, note):
        if note in self.sustained_notes:
            self.sustained_notes.remove(note)
        else:
            if note in self.rising_notes:
                self.rising_notes.remove(note)

        if self.next_frame and note in self.next_frame.all_notes:
            self.next_frame.end_note(note)

    def __str__(self):
        return "Frame(rising={}, sustained={}, duration={})".format(self.rising_notes, self.sustained_notes, self.duration)


class Framer:
    """
    Utility class to turn a StandardMIDISong into a list of Frames
    """

    # TODO must wait at least this long between two ON commands for same note
    MINIMUM_DURATION_UP = 0.04

    # TODO must wait at least this long between two OFF commands for same note
    MINIMUM_DURATION_DOWN = 0.04

    @staticmethod
    def generate_frames_from_midi(standard_midi):
        frames = [Frame()]

        recent_up = {}
        recent_down = {}

        frame_time = 0

        def new_frame(dt):
            global frame_time
            frame_time += dt
            last_frame = frames[-1]
            new = Frame(dt, last_frame)
            last_frame.finalize(new)
            frames.append(new)

        def extend_previous_frame(dt):
            global frame_time
            frame_time += dt
            frames[-1].duration += dt

        # Framer only cares about messages that pertain to notes we want to play
        for message in standard_midi.playable_messages:
            note = Note(message.note)

            if len(frames[-1].sustained_notes) == 0 or message.duration > 0:
                new_frame(message.duration)

            if message.command == StandardizedMidiSong.COMMAND_ON:
                if note in recent_up.keys():
                    last_up = recent_up[note]
                    time_since = frame_time - last_up
                    if time_since < Framer.MINIMUM_DURATION_UP:
                        extend_previous_frame(Framer.MINIMUM_DURATION_UP - time_since)
                frames[-1].start_note(note)
                recent_down[note] = frame_time
            elif message.command == StandardizedMidiSong.COMMAND_OFF:
                if note in recent_down.keys():
                    last_down = recent_down[note]
                    time_since = frame_time - last_down
                    if time_since < Framer.MINIMUM_DURATION_DOWN:
                        extend_previous_frame(Framer.MINIMUM_DURATION_DOWN - time_since)
                frames[-1].end_note(note)
                recent_up[note] = frame_time

        return frames


class Tabulation:
    """
    Represents a list of positions on a Fret that will play all Notes in a Frame
    Used for pathfinding
    """
    NODE_COUNT = 0

    def __init__(self, frame, fret, positions):
        self.frame = frame
        self.fret = fret
        self.positions = positions
        self.id = Tabulation.NODE_COUNT
        Tabulation.NODE_COUNT += 1

    def __hash__(self):
        return self.id

    def __eq__(self, other):
        return isinstance(other, Tabulation) and self.id == other.id

    def __repr__(self):
        return "FretNode(fret={}, positions={}, frame={})".format(self.fret, self.positions, self.frame)


class Tabulator:
    @staticmethod
    def tabulate_frame(frame):

        tabs = []
        if len(frame.all_notes) == 0:
            # we can play nothing from anywhere on the guitar...
            for fret in Guitar.FRETS:
                fret_node = Tabulation(frame, fret, [])
                tabs.append(fret_node)
            return tabs
        else:
            if frame.previous:
                previous_frets = [tab.fret for tab in frame.previous.possible_tabs]
            else:
                previous_frets = Guitar.FRETS

            # we can only play where we could play before
            for fret in previous_frets:
                for tab in Tabulator.positions_for_notes_on_fret(fret, frame.all_notes):
                    fret_node = Tabulation(frame, fret, tab)
                    tabs.append(fret_node)

            return tabs

    @staticmethod
    def positions_for_notes_on_fret(fret, notes):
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
            if Tabulator.can_play_positions(tab):
                good.append(tab)
        return good

    @staticmethod
    def can_play_positions(positions):
        strings = [0]*Guitar.NUM_STRINGS
        # given tab on same fret, we need to test strings do not collide
        for p in positions:
            strings[p.string] += 1
        return max(strings) < 2


class Song:
    """
    A list of Frames generated by the Framer
    Uses Tabulator and Simplifier to become playable
    Provides a list of positions and delays to be played to best play the Frames
    """
    def __init__(self, frames):
        self.frames = frames

        self.graph = networkx.DiGraph()
        self.first_node = "first_node"
        self.graph.add_node(self.first_node)
        self.last_node = "last_node"
        self.graph.add_node(self.last_node)

    def get_path(self):
        for frame in self.frames:
            frame.generate_tabs()
            for tab in frame.playable_tabs:
                self.graph.add_node(tab)
                if frame.previous:
                    for previous_tab in frame.previous.playable_tabs:
                        previous_tab.connect_to(tab, Guitar.TIMING_DATA)
                else:
                    self.graph.add_edge(self.first_node, tab)

        for tab in self.frames[-1].playable_tabs:
            self.graph.add_edge(tab, self.last_node, weight=1)

        # TODO assign fret to Positions with fret=-1 to make Guitar happy
        return networkx.dijkstra_path(self.graph, self.first_node, self.last_node)[1:-1]

