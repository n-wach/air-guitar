from collections import namedtuple

from ODriveEase import ODrive_Axis, a0
from pidev import SerialMaster, Arduino

Position = namedtuple("Position", ["fret", "string", "row"])

class Note:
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
                if fret > 0 and fret < Guitar.NUM_FRETS:
                    p = Position(string=string, fret=fret, row=row)
                    positions.append(p)
        return positions
    
    def __repr__(self):
        return "<Note " + Note.NOTES[self.note] + ">"
        

class Guitar:
    NUM_PISTONS = 18
    NUM_STRINGS = 6
    NUM_FRETS = 11
    FRETS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    FRET_POSITIONS = [0, 458, 395, 335, 275, 220, 165, 115, 70, 27, 0]

    REQUIRED_CALLABLES = ["set_pistons"]

    PLAY_MODE_HAMMER = 0
    PLAY_MODE_STRUM = 1

    # these can't be played in hammer mode,
    # but are really important during strum mode
    REAR_STRING_NOTES = [40, 45, 50, 55, 59, 64]
    
    def __init__(self, arduino_address):
        self.serial = SerialMaster()
        self.arduino = Arduino(self.serial, arduino_address)
        if not hasattr(self.arduino, "set_pistons"):
            raise ValueError("Arduino missing required Callables!  Check address")
        self.last_out = None
        self.positions = []
        self.update()
        self.stepper = ODrive_Axis(a0)
        self.stepper.home(0.1)
        self.stepper_position = 0
        self.current_fret = self.NUM_FRETS - 1
        self.play_mode = Guitar.PLAY_MODE_HAMMER

    def check_callables(self):
        for c in Guitar.REQUIRED_CALLABLES:
            if not hasattr(self.arduino, c):
                raise ValueError("Arduino missing required '" + c + "'!  Check address")

    def set_play_mode(self, play_mode):
        if self.play_mode != play_mode:
            self.play_mode = play_mode
            self.clear_positions()

    def go_to_fret(self, fret):
        if self.current_fret == fret:
            return
        self.set_pistons([False]*Guitar.NUM_PISTONS)
        new_position = self.FRET_POSITIONS[fret]
        delta = new_position - self.stepper_position
        self.stepper.relative_move(delta)
        self.stepper_position = new_position
        self.current_fret = fret
        
    def set_muted(self, muted):
        self.arduino.set_muted(muted)
        
    def distance_to(self, fret):
        return abs(self.stepper_position - Guitar.FRET_POSITIONS[fret])

    def set_pistons(self, values):
        if len(values) != Guitar.NUM_PISTONS:
            raise ValueError("Must set all pistons")
            
        out = 0
        for i in range(Guitar.NUM_PISTONS):
            out <<= 1
            out |= values[-(i+1)]
            
        if out == self.last_out:
            return
            
        self.last_out = out
            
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
        if len(self.positions) > 0:
            if self.current_fret != self.positions[0].fret:
                self.go_to_fret(self.positions[0].fret)
        pistons = [False]*Guitar.NUM_PISTONS
        for position in self.positions:
            index = Guitar.NUM_STRINGS*position.row + position.string
            pistons[index] = True
        self.set_pistons(pistons)
        

