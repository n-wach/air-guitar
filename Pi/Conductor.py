from time import sleep
from mido import MidiFile
from Guitar import Guitar, Note
from random import randint
#import networkx as nx

guitar = Guitar(15)
    
#while True:
#    guitar.play_best_way_for_note(randint(60, 68), 0.1)
    
frames_to_play = []
# frame: {notes: [], time: ms, positions: []}

possible_positions_to_play = []

def positions_for_group_of_notes(notes):
    n_ps = []
    for note in notes:
        n_ps.append(note.positions)
    
    permutations = permutations_for_group(n_ps)
    good = []
    for permutation in permutations:
        if are_positions_compatible(permutation):
           good.append(permutation)    
    return good
    
def find_possible_positions_for_frames():
    for frame in frames_to_play:
        frame["positions"] = positions_for_group_of_notes(frame["notes"])

# oh no its recursive
def permutations_for_group(groups):
    out = []
    if len(groups) == 0:
        return []
    for i in groups[0]:
        if len(groups) > 1:
            for p in permutations_for_group(groups[1:]):
                n = [i]
                n.extend(p)
                out.append(n)
        else:
            out.append([i])
    return out
           
def are_2_positions_compatible(p1, p2):
    if not p1.fret == p2.fret:
        # piston can't be at two places at once.  that's what we have row for!
        return False
    if p1.string == p2.string:
        # can't play on the same string!
        return False
    return True
    
def are_positions_compatible(positions):
    for p1 in range(0, len(positions) - 1):
        for p2 in range(p1 + 1, len(positions)):
            pos1 = positions[p1]
            pos2 = positions[p2]
            if not are_2_positions_compatible(pos1, pos2):
                return False
    return True

def new_frame(time):
    d = {"notes": [], "time": time, "positions": []}
    if len(frames_to_play) > 0:
        for note in frames_to_play[-1]["notes"]:
            d["notes"].append(note)
    frames_to_play.append(d)

def add_to_frame(msg):
    frame = frames_to_play[-1]
    if msg.type == "note_on":
        frame["notes"].append(Note(msg.note))
    elif msg.type == "note_off":
        for note in frame["notes"]:
            if note.note == msg.note:
                frame["notes"].remove(note)
    else:
        print("Unrecognized msg:", msg)

# graph = nx.DiGraph()

def add_file_to_frames(file_name):
    midi = MidiFile(file_name)
    new_frame(0)
    for msg in midi.tracks[1]:
        if not msg.is_meta:
            if msg.time > 0:
                new_frame(msg.time)
            add_to_frame(msg)

add_file_to_frames("../MidiFiles/toTheMoon.mid")
find_possible_positions_for_frames()

for frame in frames_to_play:
    if len(frame["positions"]) > 0:
        guitar.set_positions(frame["positions"][0])
    sleep(frame["time"]/1000)
    # print(positions)


    
