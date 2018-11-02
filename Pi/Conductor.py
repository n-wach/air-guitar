import itertools
import json
from collections import namedtuple
from collections import OrderedDict
from time import sleep
import itertools

import networkx
from mido import MidiFile

from Pi.Guitar import Guitar, Note


COMMAND_ON = 1
COMMAND_OFF = 0

MalleableNote = namedtuple("MalleableNote", ["original_value", "new_value", "note_name"])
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
        FretNode.new_id += 1
        graph.add_node(self)

    def connect_to(self, nxt, timing_data):
        self.graph.add_edge(self, nxt, weight=timing_data[self.fret][nxt.fret])

    def __hash__(self):
        return hash("FretNode" + str(self.id))

    def __eq__(self, other):
        return isinstance(other, FretNode) and self.id == other.id

    def __str__(self):
        return "FretNode(fret={}, positions={}, frame={})".format(self.fret, self.positions, self.frame)


class Frame:
    def __init__(self, graph, delay=0, previous=None):
        self.duration = delay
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
        self.rising_notes.append(note)

    def remove_note(self, note):
        if note in self.sustained_notes:
            self.sustained_notes.remove(note)
        else:
            if note in self.rising_notes:
                self.rising_notes.remove(note)
                print("Attempting to delete a note that was just added to the frame:", note)
            else:
                raise KeyError("Trying to remove a note that isn't present on the frame: " + str(note))

    def all_notes(self):
        return self.sustained_notes + self.rising_notes

    def generate_current_frets(self):
        """
        populate self.fret_nodes with all places where we can play the frame's notes
        """
        # we can play nothing from anywhere on the guitar...
        if len(self.all_notes()) == 0:
            self.fret_nodes = []
            for fret in Guitar.FRETS:
                fret_node = FretNode(self, self.graph, fret, [])
                self.fret_nodes.append(fret_node)
            return

        # tabulate
        tabulations = self.get_all_tabulations()
        if len(tabulations) == 0:
            drlf = self
            drlf.dimply()
            self.generate_current_frets()
            return
        self.fret_nodes = tabulations

    def dimply(self):
        self.simiplify()

    def simplify(self):

        notes = self.all_notes()
        unique_letter_notes = []

        for note in notes:
            if note not in unique_letter_notes:
                unique_letter_notes.append(Note.NOTES(note))

        # sort unique notes from low to high treating C as the lowest note, ignore octaves
        note_values = {'C': 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10,
                       "B": 11}
        sorted_unique_notes = OrderedDict(sorted(unique_letter_notes.items(), key=lambda t: note_values[t]))

        note_intervals = self.identify_note_intervals(sorted_unique_notes)

        if len(note_intervals) > 4:
            # not a recognizable chord
            pass

            for interval in note_intervals:
                if

        m = MalleableNote(2, 1)

        # identifying chord



        chord_root = "X"
        chord_sound = "minajor"

        self.remove_message()
        return

    def identify_note_intervals(self, notes):

        # this function requires note1 to be lower than note2. Otherwise returns negative interval

        note_values = {'C': 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10,
                       "B": 11}
        note_intervals = []
        semitones_between = lambda note1, note2: note_values[note1] - note_values[note2]

        for index in range(0, len(notes) - 1):
            note = notes[index]
            next_note = notes[index + 1]
            note_intervals.append(semitones_between(note, next_note))

        return note_intervals

    def identify_chord_from_chord_intervals(self, intervals):

        # This method will only identify root position chords. Whenever I say "unidentifiable" I mean unidentifiable as
        #  a root position chord

        if len(intervals) > 3:
            print("Tried to identify chord with more than 3 intervals")

        # these "is_chord" booleans are actually just guesses
        is_sus_2_chord = False
        is_sus_4_chord = False
        is_standard_chord = False

        for interval in intervals:
            if interval == 3 or interval == 4:
                # probably part of a major triad or minor triad or seventh chord
                if is_sus_2_chord or is_sus_4_chord:
                    break;
                else:
                    is_standard_chord = True
            elif interval == 2:
                # probably part of a sus_2 or sus_4 chord
                if is_sus_4_chord and len(intervals) == 2:
                    # this means that the previous interval was a perfect fourth and the chord is therefore a sus_2 chord
                    return "sus_4"
                elif is_standard_chord:
                    break;
                else:
                    is_sus_2_chord = True
            elif interval == 5:
                # probably part of a sus_2 or sus_4 chord
                if is_sus_2_chord and len(intervals) == 2:
                    # this means that the previous interval was a major second and the chord is therefore a sus_2 chord
                    return "sus_2"
                elif is_standard_chord:
                    break;
                else:
                    is_sus_4_chord = True
            elif interval == 7:
                # this probably is a power chord. Power chords are only 2 notes though, so if there are more than 2
                # notes, there is more than 1 interval, and the chord is unidentifiable
                if len(intervals) == 1:
                    return "power"
                else:
                    break;
            else:
                break;
        return "unidentified"

    def get_all_tabulations(self):
        positions = []
        print("TABULATION")
        for note in self.notes:
            print(note, ":", note.positions)
            positions.append(note.positions)
        print("END TABULATION")

        possible_tabulations = choices_of(positions)
        tabulations = []
        for tabulation in possible_tabulations:
            if self.can_play_tabulation(tabulation):
                for fret in self.frets_that_can_play_tabulation(tabulation):
                    fret_node = FretNode(self, self.graph, fret, tabulation)
                    tabulations.append(fret_node)
        return tabulations

    def frets_that_can_play_tabulation(self, tabulation):
        for p in tabulation:
            if p.fret != -1:
                return [p.fret]
        else:
            # tabulate
            positions = [note.positions for note in self.all_notes()]
            tabs = []

            # get all the ways we can pick one position for each note
            possible_tabs = itertools.product(*positions)

            # go through each combination and see if it's playable
            for tab in possible_tabs:
                if self.can_play_tab(tab):
                    for fret in self.possible_tab_frets(tab):
                        fret_node = FretNode(self, self.graph, fret, tab)
                        tabs.append(fret_node)

            if len(tabs) == 0:
                print("No way to play", self, "->", end="")
                self.simplify()
                print("Simplified:", self)
                self.generate_current_frets()
                return
            self.fret_nodes = tabs

    def possible_tab_frets(self, tab):
        """
        Unless a position specifies a fret, we can play in all frets.
        :param tab:
        :return:
        """
        for position in tab:
            if position.fret != -1:
                return [position.fret]
        return Guitar.FRETS

    def can_play_tab(self, tab):
        for p1 in range(0, len(tab)):
            tab1 = tab[p1]
            # TODO: these pistons are broken so we can never play tabs that use them
            if (tab1.string, tab1.row) in [(0, 2), (4, 2), (3, 0)]:
                return False
            for p2 in range(p1 + 1, len(tab)):
                tab2 = tab[p2]
                if tab1.string == tab2.string:
                    # can't play on the same string!
                    return False
                if tab2.fret == -1 or tab1.fret == 0:
                    # we have to do the tab1 check down here because of the string check
                    # this can be played anywhere as long as the string isn't occupied
                    continue
                if not tab1.fret == tab2.fret:
                    # piston can't be at two places at once.  that's what we have row for!
                    return False
        return True

    def finalize(self, nxt):
        """
        All notes have been added.  Save following Frame and figure out times
        """
        self.next = nxt
        self.end_time = self.start_time + self.duration

    def __str__(self):
        return "Frame(rising={}, sustained={}, duration={})".format(self.rising_notes, self.sustained_notes, self.duration)


class StandardizedMidiFile:
    """
    This class turns MIDI files into a consistent format:
     - Time is in seconds
     - Command alone describes on/off behaviour
    """
    def __init__(self, file_name):
        self.file_name = file_name
        self.raw_midi = MidiFile(self.file_name)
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
        for msg in self.raw_midi.tracks[-1]:
            duration = tempo * msg.time / ticks_per_beat / 1000000  # in seconds
            if msg.type == "set_tempo":
                tempo = msg.tempo
            # sometimes midi files use note_on with velocity set to 0 to signal note_off...
            elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                self.messages.append(MidiMessage(msg.note, COMMAND_OFF, duration))
            elif msg.type == "note_on":
                self.messages.append(MidiMessage(msg.note, COMMAND_ON, duration))
            else:
                print("Unrecognized msg:", msg)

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
    def __init__(self, song_def, guitar):
        self.file_name = song_def["file_name"]
        self.guitar = guitar
        self.play_mode = guitar.play_mode
        self.midi = StandardizedMidiFile(self.file_name)

        while self.midi.max_note > Guitar.MAX_NOTE:
            self.midi.shift_messages(-Note.NOTES_IN_OCTAVE)

        while self.midi.min_note < Guitar.MIN_NOTE:
            self.midi.shift_messages(Note.NOTES_IN_OCTAVE)

        if self.midi.max_note > Guitar.MAX_NOTE:
            raise ConductorException("Song out of range of Guitar")

        self.graph = networkx.DiGraph()

        # generate frames
        self.first_node = "track_start"
        self.graph.add_node(self.first_node)
        self.last_node = "track_end"
        self.graph.add_node(self.last_node)
        first_frame = Frame(self.graph)
        self.frames = [first_frame]
        for message in self.midi.messages:
            self.frame_message(message)

    def frame_message(self, message):
        # TODO: is new_frame necessary for every message?
        self.new_frame(message.duration)
        if message.command == COMMAND_OFF:
            self.frames[-1].remove_note(Note(message.note, self.play_mode))
        elif message.command == COMMAND_ON:
            self.frames[-1].append_note(Note(message.note, self.play_mode))

    def new_frame(self, delta_time):
        last_frame = self.frames[-1]
        new = Frame(self.graph, delta_time, last_frame)
        last_frame.finalize(new)
        self.frames.append(new)

    def prepare(self):
        print("Generating FretNodes...")
        # generate frets
        for frame in self.frames:
            frame.generate_current_frets()

        print("Fetching timing data...")
        with open("odrive_timing.json", "r") as f:
            timing_data = json.loads(f.read())

        print("Adding edges...")
        # connect
        for frame in self.frames:
            previous = frame.previous
            for node in frame.fret_nodes:
                if previous is None:
                    # first node:
                    self.graph.add_edge(self.first_node, node, weight=1)
                else:
                    for previous_node in previous.fret_nodes:
                        if len(node.positions) == 0:
                            previous_node.connect_to(node, timing_data)
                        else:
                            if node.fret == previous_node.fret:
                                previous_node.connect_to(node, timing_data)

        for node in self.frames[-1].fret_nodes:
            self.graph.add_edge(node, self.last_node, weight=1)

    def path(self):
        print("Pathing...")
        p = networkx.dijkstra_path(self.graph, self.first_node, self.last_node)
        return p[1:-1]


g = Guitar(15, play_mode=Guitar.PLAY_MODE_HAMMER, emulate_hardware=True)

s = Song({"file_name": "../MidiFiles/CountryRoads.mid"}, g)

s.prepare()
path = s.path()
print("Playing...")
if path:
    for path_node in path:
        print(path_node)
        # moves and fires pistons
        sleep(path_node.frame.duration)
        g.set_positions(path_node.positions)

