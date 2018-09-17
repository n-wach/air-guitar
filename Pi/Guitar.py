from Communication import SerialMaster, Arduino
from time import sleep

class Guitar():
    NUM_PISTONS=18
    
    def __init__(self, arduino_address):
        self.serial = SerialMaster()
        self.arduino = Arduino(self.serial, arduino_address)
        # TODO: check that arduino has correct callables
        

    def set_pistons(self, values):
        
        if len(values) != Guitar.NUM_PISTONS:
            raise ValueError("Must set all pistons")
            
        out = 0
        for i in range(Guitar.NUM_PISTONS):
            out <<= 1
            out |= values[-(i+1)]
            
        print("Setting pistons: {0:b}".format(out))
            
        bytes_out = out.to_bytes((Guitar.NUM_PISTONS + 7) // 8 , byteorder="little")
        
        print(bytes_out)
        
        self.arduino.set_pistons(bytes_out)

    def play(self, note, time=0.25):
        if note == "-":
            sleep(time)
            return
        self.set_pistons(NOTES[note])
        sleep(time)
        self.set_pistons(NOTES["NONE"])
        sleep(0.05)


NOTES = {
    "NONE": [
    False, False, False, False, False, False,
    False, False, False, False, False, False,
    False, False, False, False, False, False],
    "ALL": [
    True, True, True, True, True, True,
    True, True, True, True, True, True,
    True, True, True, True, True, True
    ],
    "C": [
    False, True, False, False, False, False,
    False, False, False, False, False, False,
    False, False, False, False, False, False
    ],
    "G": [
    False, False, False, False, False, True,
    False, False, False, False, False, False,
    False, False, False, False, False, False
    ],
    "A": [
    False, False, False, False, False, False,
    False, False, False, False, False, False,
    False, False, False, False, False, True
    ],
    "F": [
    False, False, True, False, False, False,
    False, False, False, False, False, False,
    False, False, False, False, False, False
    ],
    "E": [
    False, False, False, False, False, False,
    False, False, False, False, False, False,
    False, False, False, False, True, False
    ],
    "D": [
    False, False, False, False, True, False,
    False, False, False, False, False, False,
    False, False, False, False, False, False
    ],
    
    
}

g = Guitar(15)
for note in "CCGGAAG-FFEEDDC-":
    g.play(note, 0.5)
    
    
