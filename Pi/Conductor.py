from collections import namedtuple
from time import sleep

import networkx
from mido import MidiFile

from Pi.Guitar import Guitar, Note

# g = Guitar(15)

COMMAND_ON = 1
COMMAND_OFF = 0
MidiMessage = namedtuple("MidiMessage", ["note", "command", "time"])
MalleableNote = namedtuple("MalleableNote", ["original_value", "new_value", "note_name"])


class PlayableMessage:
    def __init__(self, midimsg, play_mode=Guitar.PLAY_MODE_HAMMER):
        self.midimsg = midimsg
        self.note = Note(midimsg.note, play_mode)


class FretNode:
    new_id = 1

    def __init__(self, frame, graph, fret, positions):
        self.frame = frame
        self.graph = graph
        self.fret = fret
        self.positions = positions
        self.next_frets = []
        self.id = FretNode.new_id
        self.time = 0
        FretNode.new_id += 1
        graph.add_node(self)

    def connect_to(self, nxt):
        self.time = self.frame.duration
        self.next_frets.append(nxt)
        self.graph.add_edge(self, nxt, weight=abs(nxt.fret - self.fret))

    def __hash__(self):
        return hash("FretNode" + str(self.id))

    def __eq__(self, other):
        if isinstance(other, int):
            return False
        else:
            return self.id == other.id

    def __str__(self):
        return "FretNode(fret={}, positions={}, time={})".format(self.fret, self.positions, self.time)


class Frame:
    def __init__(self, graph, delay=0, previous=None):
        self.duration = delay
        self.start_time = 0
        self.end_time = 0
        self.constant_messages = []
        self.rising_messages = []
        self.previous = previous
        self.fret_nodes = []
        self.notes = []
        self.graph = graph
        self.next = None
        if previous is not None:
            self.start_time = previous.end_time
            # constants becomes union of all previous messages
            self.constant_messages = previous.all_messages()

    def finalize(self, nxt):
        self.next = nxt
        self.end_time = self.start_time + self.duration

    def append_message(self, m):
        self.rising_messages.append(m)

    def remove_message(self, m):
        for j in self.constant_messages:
            if j.note == m.note:
                self.constant_messages.remove(j)
                break
        else:
            for j in self.rising_messages:
                if j.note == m.note:
                    self.rising_messages.remove(j)
                    print("Attempting to delete a message that was just added to the frame...")
                    break
            else:
                raise KeyError("Trying to delete a message that isn't present on the frame")

    def all_messages(self):
        return self.constant_messages + self.rising_messages

    def generate_current_frets(self, play_mode):
        # update notes
        self.notes = []
        for message in self.all_messages():
            self.notes.append(PlayableMessage(message, play_mode).note)

        if len(self.notes) == 0:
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
        numerical_notes = []
        malleable_note = []
        for message in self.all_messages():
            numerical_notes.append(message.note)


        letter_notes = []

        for note in numerical_notes:
            letter_notes.append(Note.NOTES(note))

        m = MalleableNote(2, 1)


        chord_root = "X"
        chord_sound = "minajor"

        self.remove_message()
        return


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
        return Guitar.FRETS

    def can_play_tabulation(self, tabulation):
        for p1 in range(0, len(tabulation)):
            tab1 = tabulation[p1]
            if tab1.fret == -1:
                continue
            if tab1.string == 0 and tab1.row == 2:
                return False
            if tab1.string == 4 and tab1.row == 2:
                return False
            if tab1.string == 3 and tab1.row == 0:
                return False
            for p2 in range(p1 + 1, len(tabulation)):
                tab2 = tabulation[p2]
                if tab1.string == tab2.string:
                    # can't play on the same string!
                    return False
                if tab2.fret == -1:
                    # this can be played anywhere as long as the string isn't occupied
                    continue
                if not tab1.fret == tab2.fret:
                    # piston can't be at two places at once.  that's what we have row for!
                    return False
        return True

    def __str__(self):
        return "Frame(messages=" + str(self.all_messages()) + ")"


class Song:
    """
    THE CURRENT IMPLEMENTATION OF SONG REQUIRES THAT ALL MIDI FILES ARE PLAYABLE.
    """

    def __init__(self, song_def):
        self.file_name = song_def["file_name"]
        self.midi = MidiFile(self.file_name)

        self.graph = networkx.DiGraph()

        # filter messages
        self.tempo = 500000
        self.messages = []
        for raw_msg in self.midi.tracks[-1]:
            if raw_msg.is_meta:
                print(raw_msg)
                if raw_msg.type == "set_tempo":
                    self.tempo = raw_msg.tempo
            else:
                self.add_raw_message(raw_msg)

        # generate frames
        self.first_node = -1
        self.graph.add_node(self.first_node)
        self.last_node = -2
        self.graph.add_node(self.last_node)
        first_frame = Frame(self.graph)
        self.frames = [first_frame]
        for message in self.messages:
            self.frame_message(message)

    def frame_message(self, message):
        if message.command == COMMAND_OFF:
            self.new_frame(message.time)
            self.frames[-1].remove_message(message)
        elif message.command == COMMAND_ON:
            self.new_frame(message.time)
            self.frames[-1].append_message(message)

    def new_frame(self, delta_time):
        last_frame = self.frames[-1]
        n = Frame(self.graph, delta_time, last_frame)
        last_frame.finalize(n)
        self.frames.append(n)

    def add_raw_message(self, m):
        tempo = self.tempo
        ticks_per_beat = self.midi.ticks_per_beat
        duration = tempo * m.time / ticks_per_beat / 1000000
        # in seconds

        if m.type == "note_on":
            if m.velocity == 0:
                self.messages.append(MidiMessage(m.note, COMMAND_OFF, duration))
            else:
                self.messages.append(MidiMessage(m.note, COMMAND_ON, duration))
        elif m.type == "note_off":
            self.messages.append(MidiMessage(m.note, COMMAND_OFF, duration))
        else:
            print("Unrecognized msg:", m)

    def prepare(self, play_mode=Guitar.PLAY_MODE_STRUM):
        # generate frets
        for frame in self.frames:
            frame.generate_current_frets(play_mode)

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
                            previous_node.connect_to(node)
                        else:
                            if node.fret == previous_node.fret:
                                previous_node.connect_to(node)

        for node in self.frames[-1].fret_nodes:
            self.graph.add_edge(node, self.last_node, weight=1)

    def path(self):
        print("Pathing...")
        p = networkx.dijkstra_path(self.graph, self.first_node, self.last_node)
        print("Found path")
        return p[1:-1]


def choices_of(groups):
    choices = []
    if len(groups) == 0:
        return []
    for i in groups[0]:
        if len(groups) > 1:
            for p in choices_of(groups[1:]):
                n = [i]
                n.extend(p)
                choices.append(n)
        else:
            choices.append([i])
    return choices


mode = Guitar.PLAY_MODE_HAMMER

s = Song({"file_name": "../MidiFiles/CountryRoads.mid"})
"""

"""
s.prepare(mode)
p = s.path()

if p:
    g = Guitar(15)
    g.play_mode = mode
    for n in p:
        print(n)
        # moves and fires pistons
        sleep(n.time)
        g.set_positions(n.positions)


"""
C3, E3, G3
G3, B3, D3
F3, A3, C3
"""
