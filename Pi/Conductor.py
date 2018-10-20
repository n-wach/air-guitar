from collections import namedtuple
from time import sleep

from mido import MidiFile

from .Guitar import Guitar, Note, Position

g = Guitar(15)

COMMAND_ON = 0
COMMAND_OFF = 0
MidiMessage = namedtuple("MidiMessage", ["note", "command", "time"])


play_table = {}


class PlayableMessage:
    def __init__(self, midimsg, play_mode=Guitar.PLAY_MODE_HAMMER):
        self.midimsg = midimsg
        self.note = midimsg.note
        self.set_positions(play_mode)

    def set_positions(self, play_mode):
        positions = []
        for string in range(Guitar.NUM_STRINGS):
            rear_note = Guitar.REAR_STRING_NOTES[string]
            for row in range(Guitar.NUM_ROWS):
                fret = self.note - rear_note - row
                if fret > 0 and fret < Guitar.NUM_FRETS:
                    p = Position(string=string, fret=fret, row=row)
                    positions.append(p)
        return positions


class FretNode:
    def __init__(self, frame, fret):
        self.frame = frame
        self.fret = fret
        self.next_frets = []


class Frame:
    def __init__(self, delay=0, previous=None):
        self.duration = delay
        self.start_time = 0
        self.end_time = 0
        self.constant_messages = []
        self.rising_messages = []
        self.previous = previous
        self.fret_nodes = []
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
        if m in self.constant_messages:
            self.constant_messages.remove(m)
        else:
            if m in self.rising_messages:
                print("Trying to delete a message that was just added to the frame...")
            else:
                raise KeyError("Trying to delete a message that isn't present on the frame")

    def all_messages(self):
        return self.constant_messages + self.rising_messages

    def generate_frets(self, play_mode):
        frets = [FretNode(self, f) for f in range(Guitar.NUM_FRETS)]

        tabulations = self.get_all_tabulations()
        if len(tabulations) == 0:
            print("No ways to play:", self.notes)



        self.fret_nodes = frets

    def possible_frets(self):
        f = []
        for t in self.tabulations:
            if t[0].fret not in f:
                f.append(t[0].fret)
        return f

    def get_all_tabulations(self):
        positions = []
        for note in self.all_messages():
            ps = []
            for p in note.positions:
                ps.append(p)
            positions.append(ps)

        possible_tabulations = choices_of(positions)
        tabulations = []
        for tabulation in possible_tabulations:
            if self.can_play_tabulation(tabulation):
                tabulations.append(tabulation)
        return tabulations


    def can_play_tabulation(self, tabulation):
        for p1 in range(0, len(tabulation) - 1):
            for p2 in range(p1 + 1, len(tabulation)):
                tab1 = tabulation[p1]
                tab2 = tabulation[p2]
                if not tab1.fret == tab2.fret:
                    # piston can't be at two places at once.  that's what we have row for!
                    return False
                if tab1.string == tab2.string:
                    # can't play on the same string!
                    return False
        return True

    def propagate_frets(self):
        if len(self.all_messages()) == 0:
            # all frets are playable
            pass


class Song:
    """
    THE CURRENT IMPLEMENTATION OF SONG REQUIRES THAT ALL MIDI FILES ARE PLAYABLE.
    """
    def __init__(self, song_def):
        self.file_name = song_def["file_name"]
        self.midi = MidiFile(self.file_name)

        # filter messages
        self.messages = []
        for raw_msg in self.midi.tracks[1]:
            if not raw_msg.is_meta:
                self.add_raw_message(raw_msg)

        # generate frames
        self.frames = [Frame()]
        for message in self.messages:
            self.frame_message(message)

    def frame_message(self, message):
        if message.command == COMMAND_OFF:
            self.frames[-1].remove_message(message)
        elif message.command == COMMAND_ON:
            self.frames[-1].append_message(message)

        if message.time != 0:
            self.new_frame(message.time)

    def new_frame(self, delta_time):
        last_frame = self.frames[-1]
        n = Frame(delta_time, last_frame)
        last_frame.finalize(n)
        self.frames.append(n)

    def add_raw_message(self, m):
        if m.type == "note_on":
            if m.velocity == 0:
                self.messages.append(MidiMessage(m.note, COMMAND_OFF, m.time))
            else:
                self.messages.append(MidiMessage(m.note, COMMAND_ON, m.time))
        elif m.type == "note_off":
            self.messages.append(MidiMessage(m.note, COMMAND_OFF, m.time))
        else:
            print("Unrecognized msg:", m)


class Note:
    """
    A Note represents a musical Note produced by the Guitar that we want to play.
    self.note is the midi representation of a note.  Which values correspond to which notes is given by Note.NOTES
    self.positions lists all possible ways of playing a note.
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

    def __init__(self, note):
        self.note = note
        self.positions = self.get_positions()

    def get_positions(self):
        positions = []
        for string in range(Guitar.NUM_STRINGS):
            rear_note = Guitar.REAR_STRING_NOTES[string]
            for row in range(3):
                fret = self.note - rear_note - row
                if 0 < fret < Guitar.NUM_FRETS:
                    p = Position(string=string, fret=fret, row=row)
                    positions.append(p)
        return positions

    def __repr__(self):
        return "<Note " + Note.NOTES[self.note] + ">"


class Frame:
    def __init__(self, previous=None, time=0):
        self.time = time
        self.notes = []
        self.previous = previous
        self.tabulations = []
        if previous:
            for n in previous.notes:
                self.notes.append(n)
        self.tabulate()
        
    def __repr__(self):
        return "Frame <time={}, tabulations={}, notes={}>".format(self.time, len(self.tabulations), self.notes)
        
    def tabulate(self):
        frets = []
        if self.previous:
            frets = self.previous.possible_frets()
        tabulations = self.get_all_tabulations(frets)
        if len(tabulations) == 0:
            print("No ways to play:", self.notes)
            
        self.tabulations = tabulations
        
    def possible_frets(self):
        f = []
        for t in self.tabulations:
            if t[0].fret not in f:
                f.append(t[0].fret)
        return f
    
    def get_all_tabulations(self, frets):
        positions = []
        print(frets)
        for note in self.notes:
            if len(frets) == 0:
                positions.append(note.positions)
            else:
                ps = []
                for p in note.positions:
                    if p.fret in frets:
                        ps.append(p)
                positions.append(ps)
                
        possible_tabulations = choices_of(positions)
        tabulations = []
        for tabulation in possible_tabulations:
            if self.can_play_tabulation(tabulation):
                tabulations.append(tabulation)
        return tabulations
        
    def add_note(self, note):
        self.notes.append(note)
        self.tabulate()
        
    def remove_note(self, remove_note):
        for n in self.notes:
            if n.note == remove_note.note:
                self.notes.remove(n)
        self.tabulate()


   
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


frames = [Frame(previous=None, time = 0)]


def add_to_frame(msg):
    
    if msg.type == "note_on":
        if msg.velocity == 0:
            frames.append(Frame(frames[-1], msg.time))
            frame = frames[-1]
            frame.remove_note(Note(msg.note))
        else:
            frames.append(Frame(frames[-1], msg.time))
            frame = frames[-1]
            frame.add_note(Note(msg.note))
    elif msg.type == "note_off":
        frames.append(Frame(frames[-1], msg.time))
        frame = frames[-1]
        frame.remove_note(Note(msg.note))
    else:
        print("Unrecognized msg:", msg)


def add_file_to_frames(file_name):
    midi = MidiFile(file_name)
    for msg in midi.tracks[1]:
        if not msg.is_meta:
            print(msg)
            add_to_frame(msg)
            print(frames[-1])
            # input()


add_file_to_frames("../MidiFiles/twinkle_twinkle.mid")
"""
C3, E3, G3
G3, B3, D3
F3, A3, C3
"""


for frame in frames:
    if len(frame.tabulations) > 0:
        fret = guitar.current_fret
        tab = None
        for i in frame.tabulations:
            if i[0].fret == fret:
                tab = i
                break
                
        if tab:
            guitar.set_positions(tab)
        else:
            guitar.set_positions(frame.tabulations[0])
    sleep(0.25)
