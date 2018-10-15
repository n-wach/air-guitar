from time import sleep, time
from mido import MidiFile
from Guitar import Guitar, Note, Position
from random import randint
from pprint import pprint

guitar = Guitar(15)

class Frame:
    def __init__(self, previous=None, time=0):
        self.time = time
        self.notes = []
        self.previous = previous
        self.tabulations = []
        if previous:
            #previous.time = time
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

frames = [Frame(previous = None, time = 0)]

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

"""
while True:
    guitar.set_muted(True)
    sleep(0.1)
    guitar.set_positions([
    Position(fret=1, string=2, row=1),
    Position(fret=1, string=3, row=1),
    Position(fret=1, string=4, row=1),])
    sleep(0.2)
    guitar.set_muted(False)
    print("A not 0")
    sleep(4)
    
    guitar.set_muted(True)
    sleep(0.1)
    guitar.set_positions([
    Position(fret=1, string=3, row=1),
    Position(fret=1, string=4, row=2),
    Position(fret=1, string=5, row=1),])
    sleep(0.2)
    guitar.set_muted(False)
    print("D not 0 or 1")
    sleep(4)
    
    guitar.set_muted(True)
    sleep(0.1)
    guitar.set_positions([
    Position(fret=1, string=1, row=1),
    Position(fret=1, string=2, row=1),
    Position(fret=1, string=3, row=0),])
    sleep(0.2)
    guitar.set_muted(False)
    print("E all")
    sleep(4)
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
    sleep(0.25) #max(1 - (time() - start_time), 0))#frame["time"]/2000)


    
