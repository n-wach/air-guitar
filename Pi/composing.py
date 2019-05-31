import itertools

import mido
import networkx
from music21.chord import Chord
from music21.pitch import Pitch

import Pi.hardware


class ComposingException(RuntimeError):
    pass


class Note(int):
    """
    Just an integer with a fancy repr
    """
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

    def __repr__(self):
        return "<{}>".format(Note.NOTES[self])


class StandardizedMidiSong:
    def __init__(self, file_name):
        """
        This class turns MIDI files into a consistent format

        Time is in seconds
        Velocity is adjusted to fall between 100 and 127
        Command alone describes on/off behaviour
        Removes silence at beginning of songs
        """
        self.file_name = file_name
        self.raw_midi = mido.MidiFile(self.file_name)
        self.num_tracks = len(self.raw_midi.tracks)
        self.standard_messages = []
        self.programs = set()
        self.process()

    def process(self):
        # combine tracks
        try:
            track = mido.merge_tracks(self.raw_midi.tracks)
        except TypeError as e:
            raise e

        # get max and min velocity for rescaling
        # get list of all programs (instruments) used in song
        print("Fetching velocities")
        min_vel = 127
        max_vel = 0
        for msg in track:
            # sometimes note_off is written as note_on with velocity = 0
            if msg.type == "note_on" and msg.velocity != 0:
                min_vel = min(min_vel, msg.velocity)
                max_vel = max(max_vel, msg.velocity)
            if msg.type == "program_change":
                self.programs.add(msg.program)

        vel_range = max_vel - min_vel

        desired_min = 100
        desired_max = 127

        desired_range = desired_max - desired_min

        # used to removed silence at start of track
        has_note = False

        print("Adjusting times and velocities")
        tempo = 500000  # default MIDI tempo
        ticks_per_beat = self.raw_midi.ticks_per_beat
        for msg in track:
            duration = tempo * msg.time / ticks_per_beat / 1000000  # to seconds
            duration = duration if has_note else 0  # skip to first note
            if msg.type == "set_tempo":
                tempo = msg.tempo
                # sometimes note_off is written as note_on with velocity = 0
            elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                m = mido.Message("note_off", channel=msg.channel, note=msg.note, time=duration)
                self.standard_messages.append(m)
            elif msg.type == "note_on":
                o_v = msg.velocity - min_vel
                new_vel = desired_max if vel_range is 0 else (int((o_v * desired_range / vel_range)) + desired_min)
                m = mido.Message("note_on", channel=msg.channel, note=msg.note, velocity=new_vel, time=duration)
                self.standard_messages.append(m)
                has_note = True
            else:
                self.standard_messages.append(msg.copy(time=duration))


class Simplifier:
    @staticmethod
    def simplify_frame(frame):
        """
        Removes the "least important" note from a frame

        :param frame: to simplify
        :return: None
        """
        chord_pitches = set(Pitch(midi=int(note)) for note in frame.all_notes)

        # removing top pitch
        # can use min(array of notes)
        top_pitch = max(chord_pitches)
        # print(top_pitch, chord_pitches)
        chord_pitches.remove(top_pitch)

        if len(chord_pitches) == 0:
            raise ComposingException("Simplifier cannot simplify a frame with only one note.")

        # first step is to remove redundant notes
        chord = Chord(chord_pitches)

        # second step is to move every pitch besides the bass pitch to within an octave above the bass pitch
        # at this point, there are no redundant notes in the chord. Otherwise, this method would have already returned.
        new_chord = Simplifier.move_pitches_to_octave_above_bass(chord)
        if chord_pitches != set(new_chord.pitches):
            Simplifier.set_frame_notes(frame, new_chord.pitches + (top_pitch,))
            return

        # third step is to deal with funky chords that the aren't really very analyzable, and so will actually be
        # by the fourth step. I do this before the fourth step because the funky notes are less important than the core
        # notes of the chord that music21 can analyze.
        new_chord = Simplifier.remove_funky_notes_from_chord(chord)
        if chord_pitches != set(new_chord.pitches):
            Simplifier.set_frame_notes(frame, new_chord.pitches + (top_pitch,))
            return

        # fourth step is to remove the least musically important unique pitch.
        new_chord = Simplifier.remove_least_important_note(chord)
        if chord_pitches != set(new_chord.pitches):
            Simplifier.set_frame_notes(frame, new_chord.pitches + (top_pitch,))
            return

        # tried to simplify a frame with only one pitch, which is the melody pitch that was excluded in the beginning
        raise ComposingException("Couldn't simplify further. Is the highest note not playable?")

    @staticmethod
    def set_frame_notes(frame, pitches):
        # in order to preserve the accuracy of the sustained_notes and rising_notes lists, we can only end notes,
        # not add them.

        new_notes = []
        for pitch in pitches:
            new_notes.append(pitch.midi)

        old_notes = []
        for note in frame.all_notes:
            old_notes.append(int(note))

        for note in old_notes:
            if note not in new_notes:
                frame.end_note(Note(note))

    @staticmethod
    def chords_are_equal(c1, c2):
        if len(c1) != len(c2):
            return False
        return all(pitch in c1.pitches for pitch in c2.pitches)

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
        # removes notes that aren't recognized as part of the chord
        normal_notes = []
        for i in range(1, 8):
            normal_note = chord.getChordStep(i)
            if normal_note is not None:
                normal_notes.append(normal_note)
        return Chord(normal_notes)

    @staticmethod
    def remove_least_important_note(chord):
        chord_steps_in_order_of_increasing_importance = [6, 2, 4, 7, 3, 5, 1]  # ain't that nifty?
        for c in chord_steps_in_order_of_increasing_importance:
            if chord.getChordStep(c) is not None:
                chord.remove(chord.getChordStep(c))
                return chord


class Frame:
    def __init__(self, duration=0, msg_duration=0, guitar_channel=0, previous_frame=None):
        """
        Represents a specific configuration of the Guitar and a duration
        It also holds a list of MIDI messages to play while the Guitar is holding this frame

        :param duration:
        :param msg_duration:
        :param guitar_channel:
        :param previous_frame:
        """
        self.midi_messages = []
        self.guitar_channel = guitar_channel  # important if we are emulating the frame
        self.duration = duration
        self.msg_duration = msg_duration
        self.previous_frame = previous_frame
        self.next_frame = None
        self.possible_tabs = []
        self.rising_notes = []
        self.sustained_notes = previous_frame.all_notes if previous_frame else []

    def generate_tabs(self, guitar):
        self.possible_tabs = Tabulator.tabulate_frame(self, guitar)
        while len(self.possible_tabs) == 0:
            Simplifier.simplify_frame(self)
            self.possible_tabs = Tabulator.tabulate_frame(self, guitar)

    @property
    def all_notes(self):
        return self.sustained_notes + self.rising_notes

    def finalize(self, next_frame):
        self.next_frame = next_frame

    def start_note(self, note):
        if note not in self.rising_notes:
            self.rising_notes.append(note)
        if note in self.sustained_notes:
            self.sustained_notes.remove(note)

    def end_note(self, note):
        """
        Remove a note recursively in this and all future frames until it turns off

        :param note:
        """
        if note in self.sustained_notes:
            self.sustained_notes.remove(note)
        else:
            if note in self.rising_notes:
                self.rising_notes.remove(note)

        if self.next_frame and note in self.next_frame.all_notes:
            self.next_frame.end_note(note)

    def __str__(self):
        return "Frame(rising={}, sustained={}, duration={})".format(self.rising_notes,
                                                                    self.sustained_notes,
                                                                    self.duration)


class Framer:
    """
    Utility class to turn a StandardMIDISong into a list of Frames
    """
    # TODO: test these values on our slowest pistons, up might != down
    MINIMUM_DURATION_UP = 0.04
    MINIMUM_DURATION_DOWN = 0.04

    GUITAR_PROGRAMS = [24]

    @staticmethod
    def generate_frames_from_midi(standard_midi, guitar, play_everything=False):
        frames = [Frame()]

        # determines which channels to play
        guitar_programs = []
        for p in Framer.GUITAR_PROGRAMS:
            if p in standard_midi.programs:
                guitar_programs.append(p)

        if len(guitar_programs) == 0:
            if len(standard_midi.programs) == 0:
                guitar_programs.append(0)
            else:
                guitar_programs.append(list(standard_midi.programs)[0])

        guitar_channels = set()

        recent_up = {}
        recent_down = {}

        frame_time = 0

        time_since_last_frame = 0

        def new_frame(dt, t):
            nonlocal frame_time
            frame_time += dt
            last_frame = frames[-1]
            if len(guitar_channels) == 0:
                new = Frame(dt, t, 0, last_frame)
            else:
                new = Frame(dt, t, min(guitar_channels), last_frame)
            last_frame.finalize(new)
            frames.append(new)

        def extend_previous_frame(dt):
            nonlocal frame_time
            frame_time += dt
            frames[-1].duration += dt

        for msg in standard_midi.standard_messages:
            # Framer only cares about messages that pertain to notes we want to play
            if isinstance(msg, mido.MetaMessage) or not hasattr(msg, "channel"):
                continue

            time_since_last_frame += msg.time

            if msg.type == "program_change":
                print(msg)
                if msg.program in guitar_programs or play_everything:
                    print("Adding channel", msg.channel)
                    guitar_channels.add(msg.channel)
                else:
                    print("Removing channel", msg.channel)
                    guitar_channels.discard(msg.channel)

            if (msg.channel in guitar_channels or play_everything) \
                    and (msg.type == "note_on" or msg.type == "note_off") \
                    and guitar.min_note <= msg.note <= guitar.max_note:

                note = Note(msg.note)

                if msg.time > 0 or len(frames[-1].sustained_notes) == 0:
                    new_frame(time_since_last_frame, msg.time)
                    time_since_last_frame = 0

                if msg.type == "note_on":
                    if note in recent_up.keys():
                        last_up = recent_up[note]
                        time_since = frame_time - last_up
                        if time_since < Framer.MINIMUM_DURATION_UP:
                            extend_previous_frame(Framer.MINIMUM_DURATION_UP - time_since)
                    frames[-1].start_note(note)
                    recent_down[note] = frame_time

                elif msg.type == "note_off":
                    if note in recent_down.keys():
                        last_down = recent_down[note]
                        time_since = frame_time - last_down
                        if time_since < Framer.MINIMUM_DURATION_DOWN:
                            extend_previous_frame(Framer.MINIMUM_DURATION_DOWN - time_since)
                    frames[-1].end_note(note)
                    recent_up[note] = frame_time

            else:
                frames[-1].midi_messages.append(msg)

        return frames


class Tabulation:
    TAB_COUNT = itertools.count(0)

    def __init__(self, frame, state):
        """
        Represents a list of positions on a Fret that will play all Notes in a Frame
        Used for pathfinding
        """
        self.frame = frame
        self.state = state
        self.id = next(Tabulation.TAB_COUNT)

    def __hash__(self):
        return self.id

    def __eq__(self, other):
        return isinstance(other, Tabulation) and self.id == other.id

    def __repr__(self):
        return "Tab(state={}, frame={})".format(self.state, self.frame)


class Tabulator:
    @staticmethod
    def tabulate_frame(frame, guitar):
        """
        Given frame and guitar, returns a list of Tabulations
        that are capable of playing all of the notes in the frame

        Uses simplifier to remove notes until possible

        :param frame:
        :param guitar:
        :return:
        """
        tabs = []
        if len(frame.all_notes) == 0:
            # we can play nothing from anywhere on the guitar...
            for state in guitar.states:
                tab = Tabulation(frame, state)
                tabs.append(tab)
            return tabs
        else:
            if len(frame.sustained_notes) != 0:
                previous_states = [tab.state for tab in frame.previous_frame.possible_tabs]
            else:
                previous_states = guitar.states

            # we can only play where we could play before
            for state in previous_states:
                if Tabulator.state_can_play_frame(state, frame):
                    tabs.append(Tabulation(frame, state))

            return tabs

    @staticmethod
    def state_can_play_frame(state, frame):
        # assert all notes have a corresponding piston
        if not state.can_play_all_notes(frame.all_notes):
            return False

        # can't play two notes on the same string!
        pistons = state.get_pistons_for_notes(frame.all_notes)
        strings = [0] * Pi.hardware.Guitar.NUM_STRINGS
        for piston in pistons:
            strings[piston.string] += 1
        return max(strings) < 2


class Song:
    def __init__(self, frames):
        """
        A list of Frames generated by the Framer
        Uses Tabulator and Simplifier to become playable
        Provides a list of positions and delays to be played to best play the Frames
        """
        self.frames = frames
        self.total_length = sum(frame.duration for frame in frames)
        self.graph = networkx.DiGraph()
        self.first_node = "first_node"
        self.graph.add_node(self.first_node)
        self.last_node = "last_node"
        self.graph.add_node(self.last_node)

    def get_path(self, guitar):
        """
        Determines the optimal tabulation for each frame to minimize time and bad pistons
        :param guitar:
        :return:
        """
        # TODO: This can be optimized significantly by breaking the pathing up into sections between frames with only one tab
        print("Adding tabs to graph")
        for frame in self.frames:
            frame.generate_tabs(guitar)
            for tab in frame.possible_tabs:
                self.graph.add_node(tab)
                if frame.previous_frame:
                    for previous_tab in frame.previous_frame.possible_tabs:
                        travel_time = Pi.hardware.Guitar.TIMING_DATA[previous_tab.state.id][tab.state.id]

                        state_expense = tab.state.weight * Pi.hardware.HardwareState.WEIGHT_MULTIPLIER

                        total_weight = travel_time + state_expense

                        self.graph.add_edge(previous_tab, tab, weight=total_weight)
                else:
                    self.graph.add_edge(self.first_node, tab)

        for tab in self.frames[-1].possible_tabs:
            self.graph.add_edge(tab, self.last_node, weight=1)

        print("Pathing...")
        return networkx.dijkstra_path(self.graph, self.first_node, self.last_node)[1:-1]
