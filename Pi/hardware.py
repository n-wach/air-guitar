import json
from collections import namedtuple
from time import sleep, time

"""
hardware.py

Provides hardware ties for DPEA Air Guitar Project
"""



# fret == -1 and row == -1 if can be played on any fret
class Position:
    def __init__(self, fret, string, row, note=None):
        self.fret = fret
        self.string = string
        self.row = row
        self.note = note

    def __hash__(self):
        return hash((self.fret, self.string, self.row))

    def __eq__(self, other):
        return isinstance(other, Position) and self.fret == other.fret and self.row == other.row and self.string == other.string

    def __repr__(self):
        return "<Position f{}, s{}, r{}>".format(self.fret, self.string, self.row)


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
    Guitar play mode is determined on __init__ and may not be changed
    """
    TIMING_DATA_PATH = "../Pi/odrive_timing.json"

    with open(TIMING_DATA_PATH, "r") as file:
        TIMING_DATA = json.loads(file.read())

    PLAY_MODE_HAMMER = "hammer"
    PLAY_MODE_STRUM = "strum"
    PLAY_MODE_MUTE_HAMMER = "mute_hammer"

    NUM_STRINGS = 6
    STRINGS = [0, 1, 2, 3, 4, 5]

    NUM_FRETS = 9
    FRETS = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    FRET_POSITIONS = [73940, 63030, 53102, 43437, 34267, 25818, 17843, 10347, 4188]

    NUM_ROWS = 3
    ROWS = [0, 1, 2]

    NUM_PISTONS = NUM_STRINGS * NUM_ROWS
    NUM_MUTES = NUM_STRINGS

    ALL_PISTONS = NUM_PISTONS + NUM_MUTES

    REAR_STRING_NOTES = [40, 45, 50, 55, 59, 64]

    BAD_POSITIONS = [
        Position(1, 5, 2),
        Position(1, 4, 2),
        Position(1, 3, 2),
        Position(1, 2, 2),
        Position(2, 5, 2),
        Position(2, 4, 2),
        Position(2, 3, 2),
        Position(2, 2, 2),
        Position(3, 4, 2)
    ]

    # in PLAY_MODE_STRUM, we can play 1 lower (subtract 1)
    MIN_NOTE = min(REAR_STRING_NOTES) + 1
    MAX_NOTE = max(REAR_STRING_NOTES) + max(FRETS) + max(ROWS) - 1

    MUTE_DELAY = 0.1
    MUTE_PISTONS = [18, 19, 20, 21, 22, 23]

    # recalculate odrive timings after editing any of these values!
    STEPPER_VEL_GAIN = 0.0005
    STEPPER_POS_GAIN = 30
    STEPPER_VEL_LIMIT = 10 ** 8
    STEPPER_CURR_LIMIT = 15

    STEPPER_HOME_SEEK_CURRENT = 6
    STEPPER_HOME_VERIFY_CURRENT = 4
    STEPPER_HOME_EXPECTED_DISTANCE = 75770
    STEPPER_HOME_DELAYS = 0.5
    STEPPER_HOME_TOLERANCE = 200

    STEPPER_FRET_TOLERANCE = 1000

    REQUIRED_CALLABLES = ["set_pistons"]

    COMMON_SERIAL_MASTER = None

    def __init__(self, arduino_address=15, emulate_motor=False, emulate_arduino=False, emulate_hardware=False, play_mode=PLAY_MODE_HAMMER):
        self.note_position_cache = {}
        self.play_mode = play_mode

        # positions != last_values to force retransmission
        self.last_values = [True] * Guitar.ALL_PISTONS
        self.last_out = None
        self.positions = []
        self.current_fret = Guitar.NUM_FRETS - 1
        self.desired_fret = self.current_fret

        self.emulate_motor = emulate_motor or emulate_hardware
        self.emulate_arduino = emulate_arduino or emulate_hardware

        if self.emulate_arduino:
            class EmulatedSerial(object):
                status = 0

            class EmulatedArduino(object):
                def __init__(self, serial):
                    self.serial = serial

                def set_pistons(self, pistons):
                    print("Emulated set_pistons", pistons)

            self.arduino = EmulatedArduino(EmulatedSerial())
        else:
            from pidev import SerialMaster, Arduino

            if not Guitar.COMMON_SERIAL_MASTER:
                Guitar.COMMON_SERIAL_MASTER = SerialMaster()

            self.arduino = Arduino(Guitar.COMMON_SERIAL_MASTER, arduino_address)
            for c in Guitar.REQUIRED_CALLABLES:
                if not hasattr(self.arduino, c):
                    raise ValueError("Arduino missing required '" + c + "'!  Check address")

        # connect stepper motor
        if self.emulate_motor:
            class EmulatedODriveAxis(object):
                def __init__(self, guitar):
                    self.guitar = guitar

                def go_to(self, pos, tolerance):
                    t = Guitar.TIMING_DATA[self.guitar.current_fret][self.guitar.desired_fret]
                    print("Emulated go_to {} in {}".format(pos, t))
                    sleep(t)

                def get_pos(self):
                    return Guitar.FRET_POSITIONS[self.guitar.current_fret]

            self.stepper = EmulatedODriveAxis(self)
        else:
            from Pi.ODriveEase import ODriveAxis, find_odrive

            print("Finding ODrive Stepper...")
            odrv0 = find_odrive()
            self.stepper = ODriveAxis(odrv0.axis1)
            self.stepper.set_vel_gain(Guitar.STEPPER_VEL_GAIN)
            self.stepper.set_pos_gain(Guitar.STEPPER_POS_GAIN)
            self.stepper.set_vel_limit(Guitar.STEPPER_VEL_LIMIT)
            if not self.stepper.axis.motor.is_calibrated:
                print("Calibrating ODrive Stepper...")
                self.stepper.calibrate()
            print("Homing...")
            self.stepper.home_with_vel(20000,
                                       length=Guitar.STEPPER_HOME_EXPECTED_DISTANCE,
                                       tolerance=Guitar.STEPPER_HOME_TOLERANCE,
                                       delay=Guitar.STEPPER_HOME_DELAYS)
            self.stepper.set_curr_limit(Guitar.STEPPER_CURR_LIMIT)

        self.go_to_fret(1)

        self.update()

        print("Guitar Ready.")

    def get_positions_for_note(self, note):
        if note in self.note_position_cache.keys():
            return self.note_position_cache[note]
        else:
            positions = []

            for string in range(Guitar.NUM_STRINGS):
                rear_note = Guitar.REAR_STRING_NOTES[string]
                if self.play_mode == Guitar.PLAY_MODE_STRUM and note.note == rear_note:
                    return [Position(-1, string, -1, note)]
                for row in range(Guitar.NUM_ROWS):
                    fret = note.note - rear_note - row
                    if 0 < fret < Guitar.NUM_FRETS:
                        p = Position(fret, string, row, note)
                        positions.append(p)

            for position in positions:
                if position in Guitar.BAD_POSITIONS:
                    positions.remove(position)

            self.note_position_cache[note] = tuple(positions)
            return self.note_position_cache[note]

    def go_to_fret(self, fret, assert_pistons_up=True):
        if self.current_fret == fret:
            return
        if assert_pistons_up:
            self.set_pistons([False] * Guitar.NUM_PISTONS)
        self.desired_fret = fret
        self.stepper.go_to(Guitar.FRET_POSITIONS[self.desired_fret - min(Guitar.FRETS)], Guitar.STEPPER_FRET_TOLERANCE)
        self.current_fret = fret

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

    def set_positions(self, positions):
        self.positions = positions
        self.update()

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

        elif self.play_mode == Guitar.PLAY_MODE_MUTE_HAMMER:
            pistons = [False] * Guitar.NUM_PISTONS + [True] * Guitar.NUM_MUTES
            for position in self.positions:
                index = Guitar.NUM_STRINGS * position.row + position.string
                pistons[index] = True
                pistons[Guitar.NUM_PISTONS + position.string] = False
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

            # user strums here


def cycle_pistons(guitar, t=0.5):
    pistons = [False] * Guitar.ALL_PISTONS
    for i in range(Guitar.ALL_PISTONS):
        pistons[i] = True
        guitar.set_pistons(pistons)
        sleep(t)
        pistons = [False] * Guitar.ALL_PISTONS
        guitar.set_pistons(pistons)
        sleep(t)


def time_frets(guitar, t=0.25):
    timing_data = [[0 for _ in range(Guitar.NUM_FRETS + 1)] for _ in range(Guitar.NUM_FRETS + 1)]
    for origin_fret in Guitar.FRETS:
        for destination_fret in Guitar.FRETS:
            guitar.go_to_fret(origin_fret)
            sleep(t)
            start_time = time()
            guitar.go_to_fret(destination_fret)
            total_time = time() - start_time
            sleep(t)
            print("From {} to {} takes {}".format(origin_fret, destination_fret, total_time))
            timing_data[origin_fret][destination_fret] = total_time

    with open(Guitar.TIMING_DATA_PATH, "w") as f:
        f.write(json.dumps(timing_data))


Piston = namedtuple("Piston", ["row", "string"])


class HardwareState:
    """
    a HardwareState represents a configuration of hardware that is capable of playing some set of notes
    motor_position is in encoder steps
    valid_positions is a tuple of Positions
    back_notes is a tuple of notes for each
    """
    ALL = tuple(((row, string) for row in Guitar.ROWS) for string in Guitar.STRINGS)

    def __init__(self, first_row_fret, motor_position, valid_pistons=ALL):
        self.motor_position = motor_position
        self.notes = tuple((Guitar.REAR_STRING_NOTES[piston.string] + first_row_fret + piston.row) for piston in valid_pistons)
        

if __name__ == "__main__":
    g = Guitar(15)
    while True:
        try:
            fret = int(input("fret?"))
            row = 0
            string = int(input("string?"))
            g.set_positions([Position(fret=fret, string=string, row=row, note=None)])
        except ValueError:
            g.set_positions([])

