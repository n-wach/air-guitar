
from mido import MidiFile

# guitar = Guitar(15)
    

    
    
def play_file(file_name):
    midi = MidiFile(file_name)
    for msg in midi.tracks[1]:
        if not msg.is_meta:
            print(msg)
            t = msg.type
            if t == "note_off":
                print("Up", msg.note, msg.velocity, msg.time)
            elif t == "note_on":
                print("Down", msg.note, msg.velocity, msg.time)
            
    
play_file("to_the_moon.mid")
