
from mido import MidiFile
from Guitar import Guitar
from random import randint

guitar = Guitar(15)
    
#while True:
#    guitar.play_best_way_for_note(randint(60, 68), 0.1)
    
    
def play_file(file_name):
    midi = MidiFile(file_name)
    for msg in midi.tracks[1]:
        if not msg.is_meta:
            print(msg)
            t = msg.type
            if t == "note_on":
                guitar.play_best_way_for_note(msg.note)
            
    
play_file("../MidiFiles/toTheMoon.mid")
