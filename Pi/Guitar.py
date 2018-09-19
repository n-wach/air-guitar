from Communication import SerialMaster, Arduino
from pidev import Stepper
from pidev import RPiMIB
from time import sleep
from collections import namedtuple

Position = namedtuple("Position", ["fret", "string", "row"])

class Note:
    def __init__(self, note):
        self.note = note
        self.positions = self.get_positions()
        
    def get_positions(self):
        positions = []
        for string in range(Guitar.NUM_STRINGS):
            rear_note = Guitar.REAR_STRING_NOTES[string]
            for row in range(3):
                fret = self.note - rear_note - row
                if fret > 0 and fret < Guitar.NUM_FRETS:
                    p = Position(string=string, fret=fret, row=row)
                    positions.append(p)
        return positions

class Guitar:
    NUM_PISTONS = 18
    NUM_STRINGS = 6
    NUM_FRETS = 11
    FRET_POSITIONS = [0, 463, 395, 335, 275, 220, 165, 115, 70, 27, 0]
    # these notes are "unplayable" because they're the 
    # result of strumming with no press which we can't do
    REAR_STRING_NOTES = [40, 45, 50, 55, 59, 64]
    
    def __init__(self, arduino_address):
        self.serial = SerialMaster()
        self.arduino = Arduino(self.serial, arduino_address)
        if not hasattr(self.arduino, "set_pistons"):
            raise ValueError("Arduino missing required Callables!  Check address")
        self.positions = []
        self.update()
        self.stepper = Stepper(port=0, speed=100)
        self.stepper.home(0)
        self.stepper_position = 0
        self.current_fret = self.NUM_FRETS - 1
        
    def go_to_fret(self, fret):
        new_position = self.FRET_POSITIONS[fret]
        delta = new_position - self.stepper_position
        self.stepper.relative_move(delta)
        self.stepper_position = new_position
        self.current_fret = fret
        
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

    #all positions MUST be in the same fret
    def add_position(self, position):
        self.add_positions([position])
    
    def add_positions(self, positions):
        print(self.positions)
        for position in positions:
            fret = position.fret
            for p in self.positions:
                if p.fret != fret:
                    raise ValueError("All positions must be in the same fret!")
            self.positions.append(position)
        self.update()
        
    def remove_position(self, position):
        self.remove_positions([position])

    def remove_positions(self, positions):
        for p in positions:
            self.positions.remove(p)
        self.update()
        
    def set_positions(self, positions):
        self.positions = positions
        self.update()
        
    def clear_positions(self):
        self.positions = []
        self.update()
        
    def update(self):
        pistons = [False]*Guitar.NUM_PISTONS
        for position in self.positions:
            index = Guitar.NUM_STRINGS*position.row + position.string
            pistons[index] = True
        self.set_pistons(pistons)
        
        
