import itertools
import json
from collections import namedtuple
from copy import deepcopy
from time import sleep, time

"""
hardware.py

Provides hardware ties for DPEA Air Guitar Project
"""

Piston = namedtuple("Piston", ["row", "string"])


class HardwareState:
    # TODO:
    """
    Idea! We can have each piston in invalid_pistons specify a weight
    corresponding to how bad it is.  Then, we can make can_play_notes
    return a weight about how bad the notes will sound!
    """
    HS_COUNT = itertools.count()
    WEIGHT_MULTIPLIER = 0.1

    def __init__(self, guitar, first_row_fret, motor_position, weight=0, invalid_pistons=None):
        """
        AN IMPORTANT FACT ABOUT HARDWARE STATES ON THE AIR GUITAR PROJECT:
            For all groups of 3 adjacent frets, a single MIDI notes can only be played one way.
            This means that we do not have to remember which specific pistons were used to play
            a frame and can instead generate them at run time

        :param guitar: guitar to generate state for
        :param first_row_fret: fret of row=0
        :param motor_position: motor encoder value for state
        :param weight: how bad the location is.  typically best
        (with fewest pistons) is 0 and increased by 1 for each subsequent one
        :param invalid_pistons: list of pistons that cannot (or shouldn't) be played from this position
        """
        self.motor_position = motor_position
        self.fret = first_row_fret
        self.weight = weight
        self.id = next(HardwareState.HS_COUNT)
        invalid_pistons = invalid_pistons if invalid_pistons else []
        notes = []
        piston_map = []
        for piston in guitar.ALL_PISTONS:
            if piston not in invalid_pistons:
                f = piston.row + self.fret
                notes.append((guitar.REAR_STRING_NOTES[piston.string] + f))
                piston_map.append(piston)
        self.notes = tuple(notes)
        self.piston_map = piston_map

    def can_play_all_notes(self, notes):
        return all(int(note) in self.notes for note in notes)

    def get_pistons_for_notes(self, notes):
        return tuple(self.piston_map[self.notes.index(int(note))] for note in notes)

    def __repr__(self):
        return "HS<fret={},id={}>".format(self.fret, self.id)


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

    NUM_ROWS = 3
    ROWS = [0, 1, 2]

    NUM_PISTONS = NUM_STRINGS * NUM_ROWS
    NUM_MUTES = NUM_STRINGS

    NUM_ALL_PISTONS = NUM_PISTONS + NUM_MUTES

    REAR_STRING_NOTES = [40, 45, 50, 55, 59, 64]

    _ALL_PISTONS = []
    for row in ROWS:
        for string in STRINGS:
            _ALL_PISTONS.append(Piston(row, string))
    ALL_PISTONS = tuple(_ALL_PISTONS)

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

    def __init__(self, arduino_address=15, emulate_motor=False, emulate_arduino=False, emulate_hardware=False,
                 play_mode=PLAY_MODE_HAMMER):
        self.states = [
            HardwareState(self, 1, 73940, 0, [Piston(2, 5),
                                              Piston(2, 4),
                                              Piston(2, 3),
                                              Piston(2, 2)]),
            HardwareState(self, 2, 63030, 0, [Piston(2, 5),
                                              Piston(2, 4),
                                              Piston(2, 3),
                                              Piston(2, 2)]),
            HardwareState(self, 3, 53102, 0, [Piston(2, 4)]),
            HardwareState(self, 4, 43437),
            HardwareState(self, 5, 34267),
            HardwareState(self, 6, 25818),
            HardwareState(self, 7, 17843),
            HardwareState(self, 8, 10347),
            HardwareState(self, 9, 4188),
        ]

        self.note_state_cache = {}
        self.play_mode = play_mode

        # positions != last_values to force retransmission
        self.last_values = [True] * Guitar.NUM_ALL_PISTONS
        self.last_out = None
        self.current_pistons = []
        self.current_state = self.states[-1]
        self.desired_state = self.current_state

        self.emulate_motor = emulate_motor or emulate_hardware
        self.emulate_arduino = emulate_arduino or emulate_hardware

        if self.emulate_arduino:
            class EmulatedSerial(object):
                status = 0

            class EmulatedArduino(object):
                def __init__(self, serial):
                    self.serial = serial

                def set_pistons(self, pistons):
                    print("Emulated set_pistons", "".join(list(map(lambda i: bin(i)[2:].zfill(8), pistons))))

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
                    self.moving_from = 0
                    self.moving_to = 0
                    self.movement_duration = 0
                    self.movement_start_time = time()

                def go_to(self, pos, tolerance):
                    try:
                        self.moving_from = self.get_pos()
                        self.moving_to = pos
                        self.movement_duration = Guitar.TIMING_DATA[self.guitar.current_state.id][self.guitar.desired_state.id]
                        self.movement_start_time = time()
                        print("Emulated go_to {} in {}".format(pos, self.movement_duration))
                        sleep(self.movement_duration)
                    except IndexError or ValueError:
                        print("goto time lookup failed")

                def get_pos(self):
                    """
                    Interpolation assuming constant velocity
                    :return: emulated motor pos
                    """
                    elapsed = time() - self.movement_start_time
                    assert elapsed >= 0
                    if elapsed >= self.movement_duration:
                        return self.moving_to
                    else:
                        progress = elapsed / self.movement_duration
                        dx = self.moving_to - self.moving_from
                        return self.moving_from + dx * progress

            self.motor = EmulatedODriveAxis(self)
        else:
            from Pi.ODriveEase import ODriveAxis, find_odrive

            print("Finding ODrive Stepper...")
            odrv0 = find_odrive()
            self.motor = ODriveAxis(odrv0.axis1)
            self.motor.set_vel_gain(Guitar.STEPPER_VEL_GAIN)
            self.motor.set_pos_gain(Guitar.STEPPER_POS_GAIN)
            self.motor.set_vel_limit(Guitar.STEPPER_VEL_LIMIT)
            if not self.motor.axis.motor.is_calibrated:
                print("Calibrating ODrive Stepper...")
                self.motor.calibrate()
            print("Homing...")
            self.motor.home_with_vel(20000,
                                     length=Guitar.STEPPER_HOME_EXPECTED_DISTANCE,
                                     tolerance=Guitar.STEPPER_HOME_TOLERANCE,
                                     delay=Guitar.STEPPER_HOME_DELAYS)
            self.motor.set_curr_limit(Guitar.STEPPER_CURR_LIMIT)

        self.go_to_safe_state()

        print("Guitar Ready.")

    def get_states_for_note(self, note):
        if note not in self.note_state_cache.keys():
            states = []

            for state in self.states:
                if note in state.notes:
                    states.append(state)

            self.note_state_cache[note] = tuple(states)

        return self.note_state_cache[note]

    def update_pistons(self, values):
        if len(values) not in [Guitar.NUM_ALL_PISTONS, Guitar.NUM_PISTONS, Guitar.NUM_MUTES]:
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
        bytes_out = out.to_bytes((Guitar.NUM_ALL_PISTONS + 7) // 8, byteorder="little")

        self.arduino.set_pistons(bytes_out)

    def set_pistons(self, pistons):
        self.current_pistons = pistons

        if self.play_mode == Guitar.PLAY_MODE_HAMMER:
            pistons = [False] * Guitar.NUM_ALL_PISTONS
            for piston in self.current_pistons:
                index = Guitar.NUM_STRINGS * piston.row + piston.string
                pistons[index] = True
            self.update_pistons(pistons)
        else:
            raise NotImplementedError("Only hammer mode is currently supported")

    def set_state(self, state, assert_pistons_up=True):
        self.desired_state = state
        if self.current_state == state:
            return
        if assert_pistons_up:
            self.set_pistons([])
        self.motor.go_to(state.motor_position, Guitar.STEPPER_FRET_TOLERANCE)
        self.current_state = state

    def play_node(self, node):
        state = node.state
        self.set_state(state)
        self.set_pistons(state.get_pistons_for_notes(node.notes))

    def get_motor_position(self):
        return self.motor.get_pos()

    def go_to_safe_state(self):
        self.set_state(self.states[4])


def cycle_pistons(guitar, t=0.5):
    pistons = [False] * Guitar.NUM_ALL_PISTONS
    for i in range(Guitar.NUM_ALL_PISTONS):
        pistons[i] = True
        guitar.update_pistons(pistons)
        sleep(t)
        pistons = [False] * Guitar.NUM_ALL_PISTONS
        guitar.update_pistons(pistons)
        sleep(t)


def time_frets(guitar, t=0.25):
    timing_data = [[0 for _ in guitar.states] for _ in guitar.states]
    for from_state in guitar.states:
        for to_state in guitar.states:
            guitar.set_state(from_state)
            sleep(t)
            start_time = time()
            guitar.set_state(to_state)
            total_time = time() - start_time
            sleep(t)
            print("From {} to {} takes {}".format(from_state, to_state, total_time))
            timing_data[from_state.id][to_state.id] = total_time

    with open(Guitar.TIMING_DATA_PATH, "w") as f:
        f.write(json.dumps(timing_data))


if __name__ == "__main__":
    g = Guitar(emulate_hardware=True)
    # prints only true which is GOOD
    for s in g.states:
        for n in s.notes:
            print(s.notes.count(n) == 1)

    # g = Guitar(15)
    # time_frets(g, t=1)
