import json
from collections import namedtuple
from time import sleep, time

from pidev import SerialMaster, Arduino

from Pi.ODriveEase import ODrive_Axis, find_odrive

# fret == -1 and row == -1 if can be played on any fret
Position = namedtuple("Position", ["fret", "string", "row", "note"])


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

    def __init__(self, note, play_mode):
        self.note = note
        self.play_mode = play_mode
        self.positions = self.get_positions()

    def get_positions(self):
        positions = []
        for string in range(Guitar.NUM_STRINGS):
            rear_note = Guitar.REAR_STRING_NOTES[string]
            if self.play_mode == Guitar.PLAY_MODE_STRUM and self.note == rear_note:
                positions.append(Position(-1, string, -1, self))
            for row in range(Guitar.NUM_ROWS):
                fret = self.note - rear_note - row
                if 0 < fret < Guitar.NUM_FRETS:
                    p = Position(string=string, fret=fret, row=row, note=self)
                    positions.append(p)
        return positions

    def __repr__(self):
        return "<Note " + Note.NOTES[self.note] + ">"

    def __eq__(self, other):
        return isinstance(other, Note) and self.note == other.note
        

class Guitar:
    """
    A Guitar connects to an Arduino on a specified address using pidev.SerialMaster.
    A Guitar does two things:
        - Controls pistons (mutes and playing)
        - Moves the piston assembly using ODrive
    A Guitar is given a list of Positions and immediately plays them if it can.
    A Guitar has two different play modes:
        - Hammer, where it makes noise by hammering strings
        - Strum, where it relies on an external player to strum the strings.  In this mode, mute pistons are dropped
    """
    PLAY_MODE_HAMMER = 0
    PLAY_MODE_STRUM = 1
    NUM_STRINGS = 6
    NUM_FRETS = 10
    NUM_ROWS = 3

    REQUIRED_CALLABLES = ["set_pistons"]

    NUM_PISTONS = NUM_STRINGS * NUM_ROWS
    NUM_MUTES = NUM_STRINGS

    ALL_PISTONS = NUM_PISTONS + NUM_MUTES

    # FRETS[0] represents an open string.  If the Guitar is operating in Strum mode,
    # these can be played if and only if no other active Positions use a string, and the string is not muted
    FRETS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    FRET_POSITIONS = [0, 74212, 63532, 53522, 43928, 35072, 27579, 18701, 11160, 4964]

    REAR_STRING_NOTES = [40, 45, 50, 55, 59, 64]

    MUTE_DELAY = 0.1
    MUTE_PISTONS = [18, 19, 20, 21, 22, 23]

    STEPPER_VEL_GAIN = 0.0005
    STEPPER_POS_GAIN = 30
    STEPPER_VEL_LIMIT = 10**8
    STEPPER_CURR_LIMIT = 15

    STEPPER_HOME_SEEK_CURRENT = 6
    STEPPER_HOME_VERIFY_CURRENT = 2
    STEPPER_HOME_EXPECTED_DISTANCE = 75770
    STEPPER_HOME_TOLERANCE = 200

    STEPPER_FRET_TOLERANCE = 500
    
    def __init__(self, arduino_address):
        self.serial = SerialMaster()
        self.arduino = Arduino(self.serial, arduino_address)
        if not hasattr(self.arduino, "set_pistons"):
            raise ValueError("Arduino missing required Callables!  Check address")
        self.last_out = None
        self.last_values = [False]*Guitar.ALL_PISTONS
        self.positions = []
        self.current_fret = Guitar.NUM_FRETS - 1
        self.desired_position = Guitar.FRET_POSITIONS[self.current_fret]
        self.play_mode = Guitar.PLAY_MODE_HAMMER
        self.update()
        print("Calibrating ODrive Stepper...")
        odrv0 = find_odrive()
        self.stepper = ODrive_Axis(odrv0.axis1)
        self.stepper.set_vel_gain(Guitar.STEPPER_VEL_GAIN)
        self.stepper.set_pos_gain(Guitar.STEPPER_POS_GAIN)
        self.stepper.set_vel_limit(Guitar.STEPPER_VEL_LIMIT)
        self.stepper.calibrate()
        print("Homing...")
        self.stepper.home(Guitar.STEPPER_HOME_SEEK_CURRENT,
                          Guitar.STEPPER_HOME_VERIFY_CURRENT,
                          Guitar.STEPPER_HOME_EXPECTED_DISTANCE,
                          tolerance=Guitar.STEPPER_HOME_TOLERANCE)
        self.stepper.set_curr_limit(Guitar.STEPPER_CURR_LIMIT)
        print("Guitar Ready.")

    def go_through_pistons(self):
        pistons = [False] * Guitar.ALL_PISTONS
        for i in range(Guitar.ALL_PISTONS):
            pistons[i] = True
            self.set_pistons(pistons)
            sleep(0.5)
            pistons = [False] * Guitar.ALL_PISTONS
            self.set_pistons(pistons)
            sleep(0.5)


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
        self.desired_position = self.FRET_POSITIONS[fret]
        self.stepper.set_pos(self.desired_position)
        self.wait_until_near_fret()
        self.current_fret = fret

    def wait_until_near_fret(self):
        while True:
            if abs(self.get_motor_position() - self.desired_position) < Guitar.STEPPER_FRET_TOLERANCE:
                break

    def set_pistons(self, values):
        if len(values) not in [Guitar.ALL_PISTONS, Guitar.NUM_PISTONS, Guitar.NUM_MUTES]:
            raise ValueError("Must set either all pistons, mute pistons, or playing pistons")

        offset = 0
        if len(values) == Guitar.NUM_MUTES:
            offset = Guitar.NUM_PISTONS

        all_values = self.last_values
        # set new values
        for i in range(len(values)):
            all_values[i + offset] = values[i]
        self.last_values = all_values

        # assemble bitmap
        out = 0
        for i in range(len(all_values)):
            out <<= 1
            out |= all_values[-(i + 1)]

        # avoid duplicate commands
        if out == self.last_out:
            return
        self.last_out = out

        # print("Setting pistons: {0:b}".format(out))
        # round number of bytes up
        bytes_out = out.to_bytes((Guitar.ALL_PISTONS + 7) // 8, byteorder="little")

        self.arduino.set_pistons(bytes_out)

    # all positions MUST be in the same fret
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
        self.set_positions([])

    def get_positions(self):
        return self.positions

    def get_motor_position(self):
        return self.stepper.get_pos()

    def update(self):
        # external code should manage moving frets, but we do this to double check
        if len(self.positions) > 0:
            self.go_to_fret(self.positions[0].fret)

        if self.play_mode == Guitar.PLAY_MODE_HAMMER:
            pistons = [False] * Guitar.ALL_PISTONS
            for position in self.positions:
                index = Guitar.NUM_STRINGS * position.row + position.string
                pistons[index] = True
            self.set_pistons(pistons)

        elif self.play_mode == Guitar.PLAY_MODE_STRUM:
            pistons = [False] * Guitar.ALL_PISTONS
            # set pistons based on positions
            for position in self.positions:
                index = Guitar.NUM_STRINGS * position.row + position.string
                pistons[index] = True

            # turn on mutes
            for i in Guitar.MUTE_PISTONS:
                # TODO only mute strings that will be hammered or released
                pistons[i] = True

            # send
            self.set_pistons(pistons)

            # wait
            sleep(Guitar.MUTE_DELAY)

            # now turn mutes off
            for p in self.positions:
                pistons[Guitar.NUM_PISTONS + p.string] = False
            self.set_pistons(pistons)


def time_frets(guitar, file="odrive_timing.json", t=0.25):
    timing_data = [[0]*Guitar.NUM_FRETS]*Guitar.NUM_FRETS
    for origin_fret in Guitar.FRETS[1:]:
        for destination_fret in Guitar.FRETS[1:]:
            if origin_fret == destination_fret:
                continue
            else:
                guitar.go_to_fret(origin_fret)
                sleep(t)
                start_time = time()
                guitar.go_to_fret(destination_fret)
                total_time = time() - start_time
                sleep(t)
                timing_data[origin_fret][destination_fret] = total_time

    with open(file, "w") as f:
        f.write(json.dumps(timing_data))

