from Communication import SerialMaster, Arduino
from pidev import Stepper
from pidev import RPiMIB
from time import sleep

class Guitar:
    NUM_PISTONS=18
    FRET_POSITIONS = [
        0,
        463,
        395,
        335,
        275,
        220,
        165,
        115,
        70,
        27,
        0,
    ]
    # these notes are "unplayable" because they're the 
    # result of strumming with no press which we can't do
    REAR_STRING_NOTES = [40, 45, 50, 55, 59, 64]

    
    def __init__(self, arduino_address):
        self.serial = SerialMaster()
        self.arduino = Arduino(self.serial, arduino_address)
        if not hasattr(self.arduino, "set_pistons"):
            raise ValueError("Arduino missing required Callables!  Check address")
        self.all_up()
        self.stepper = Stepper(port=0, speed=100)
        self.stepper.home(0)
        self.stepper_position = 0
        self.current_fret = len(self.FRET_POSITIONS) - 1
        
    def go_to_fret(self, fret):
        new_position = self.FRET_POSITIONS[fret]
        delta = new_position - self.stepper_position
        self.stepper.relative_move(delta)
        self.stepper_position = new_position
        self.current_fret = fret

    def get_ways_to_play_note(self, note):
        ways = []
        for string in range(6):
            rear_note = self.REAR_STRING_NOTES[string]
            for row in range(3):
                fret = note - rear_note - row
                if fret > 0 and fret < len(self.FRET_POSITIONS):
                    ways.append({
                        "note": note, 
                        "string": string, 
                        "fret": fret, 
                        "row": row
                    })
        return ways

    def play_note(self, d, time=0.25):
        print(d)
        self.go_to_fret(d["fret"])
        pistons = [False]*18
        pistons[6*d["row"] + d["string"]] = True
        self.set_pistons(pistons)
        sleep(time)
        self.all_up()
        sleep(0.05)
        
    def play_best_way_for_note(self, note, time=0.25):
        ways = self.get_ways_to_play_note(note)
        if len(ways) == 0:
            return
        shortest_way = ways[-1]
        for way in ways:
            if self.distance_to(shortest_way["fret"]) > self.distance_to(way["fret"]):
                shortest_way = way
        self.play_note(shortest_way, time)
        
    def distance_to(self, fret):
        return abs(self.stepper_position - Guitar.FRET_POSITIONS[fret])

    def set_pistons(self, values):
        if len(values) != Guitar.NUM_PISTONS:
            raise ValueError("Must set all pistons")
            
        out = 0
        for i in range(Guitar.NUM_PISTONS):
            out <<= 1
            out |= values[-(i+1)]
            
        # print("Setting pistons: {0:b}".format(out))
        bytes_out = out.to_bytes((Guitar.NUM_PISTONS + 7) // 8 , byteorder="little")
        
        # print(bytes_out)
        self.arduino.set_pistons(bytes_out)

    def all_up(self):
        self.set_pistons([False]*18)

"""
g = Guitar(15)
g.all_up()

desired_notes = [48, 48, 55, 55, 57, 57, 55]


for note in desired_notes:
    g.play_best_way_for_note(note)


if False:
    for note in "CCGGAAG-FFEEDDC-":
        g.play(note, 0.05)
    
    
"""
