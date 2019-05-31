import json
from collections import namedtuple
from threading import Lock
from time import sleep, time

import mido

"""
hardware.py

Provides hardware ties for DPEA Air Guitar Project
"""


class MidiDevice:
    def __init__(self, device):
        """
        Wrapper class for MIDI output
        Supports sending messages in chunks of raw data if device is Arduino to reduce packet count
        :param device: can be pidev.Arduino with forward_midi and reset_midi callables or mido IO object
        """
        self.lock = Lock()  # multithread support
        self.device = device

    def send(self, msg):
        """
        Send individual message
        :param msg:
        """
        self.lock.acquire()
        if hasattr(self.device, "forward_midi"):
            self.device.forward_midi(msg.bytes())
        else:
            self.device.send(msg)
        self.lock.release()

    def send_multiple(self, msgs):
        """
        Send list of messages ignoring timing data and batching as necessary to reduce packet count
        :param msgs:
        """
        self.lock.acquire()
        # send midi data in batches if we are using an Arduino
        if hasattr(self.device, "forward_midi"):
            data = []
            for m in msgs:
                data += m.bytes()

            # 64 is standard max message size for RS485 lib
            size = 63
            for i in range(0, len(data), size):
                chunk = data[i:min(len(data), i + size)]
                self.device.forward_midi(chunk, format_out=3)

        else:
            for m in msgs:
                self.device.send(m)
        self.lock.release()

    def send_timed(self, msgs, checker=None, starting_position=0):
        """
        Send msgs respecting their timing info and batching as necessary to reduce packet count
        :param starting_position: delay if we need to play catchup due to external delays between calls
        :param msgs: list of mido.Message to send
        :param checker: optional function to call with every message.  send_timed exits if it returns False
        :return:
        """
        start = time()
        position = -starting_position
        buffer = []

        for msg in msgs:
            if checker:
                if not checker():
                    return

            position += msg.time

            delay = max(0.0, (start + position) - time())

            # we only really batch messages that have a time of 0, but we also don't want to get behind...
            if delay > 0.01:
                self.send_multiple(buffer)
                buffer = []

            sleep(delay)

            # meta messages do nothing but cause problems
            if not isinstance(msg, mido.MetaMessage):
                buffer.append(msg)

        if len(buffer) > 0:
            self.send_multiple(buffer)

    def reset(self):
        """
        Resets all channels and silences all notes
        """
        self.lock.acquire()
        print("reset")
        if hasattr(self.device, "reset_midi"):
            self.device.serial.status = 1
            self.device.reset_midi()
        else:
            self.device.reset()
        self.lock.release()

    def all_off(self):
        """
        Silences all notes (known as a "panic" in MIDI)
        :return:
        """
        self.lock.acquire()
        print("all_off")
        if hasattr(self.device, "reset_midi"):
            self.device.serial.status = 1
            for message in mido.ports.panic_messages():
                self.device.forward_midi(message.bytes())
        else:
            self.device.panic()
        self.lock.release()


Piston = namedtuple("Piston", ["row", "string"])


class HardwareState:
    WEIGHT_MULTIPLIER = 0.1

    def __init__(self, id, guitar, first_row_fret, motor_position, weight=0, invalid_pistons=None, skip_row=1000):
        """
        AN IMPORTANT FACT ABOUT HARDWARE STATES ON THE AIR GUITAR PROJECT:
            For all groups of 4 adjacent frets, a group of MIDI notes can only be played one way.
            This means that we do not have to remember which specific pistons were used to play
            a frame and can instead generate them at run time.  Very useful and important.
        TODO: We can have each piston in invalid_pistons specify a weight
            corresponding to how bad it is.  Then, we can make can_play_notes
            return a weight about how bad the notes will sound!

        :param guitar: guitar to generate state for
        :param first_row_fret: fret of row=0
        :param motor_position: motor encoder value for state
        :param weight: how bad the location is.  typically best per fret(
            with fewest pistons) is 0 and increased by 1 for each subsequent one
        :param invalid_pistons: list of pistons that cannot (or shouldn't) be played from this position
        """
        self.motor_position = motor_position
        self.fret = first_row_fret
        self.weight = weight
        self.id = id
        invalid_pistons = invalid_pistons if invalid_pistons else []
        notes = []
        piston_map = []
        for piston in guitar.ALL_PISTONS:
            if piston not in invalid_pistons and piston.row != skip_row:
                f = piston.row + self.fret
                if piston.row >= skip_row:
                    f -= 1
                notes.append((guitar.REAR_STRING_NOTES[piston.string] + f))
                piston_map.append(piston)
        self.notes = tuple(notes)  # list of possible notes
        self.piston_map = piston_map  # list of pistons corresponding to each note

    def can_play_all_notes(self, notes):
        """
        We don't care about two notes on the same string.  That is handled later in conductor.py...
        :param notes: List of notes
        :return: if HardwareState can play all the notes
        """
        return all(int(note) in self.notes for note in notes)

    def get_pistons_for_notes(self, notes):
        """
        :param notes: List of notes
        :return: List of pistons that would play notes
        """
        return tuple(self.piston_map[self.notes.index(int(note))] for note in notes)

    def __repr__(self):
        return "HS<fret={},id={}>".format(self.fret, self.id)


class Guitar:
    TIMING_DATA_PATH = "../Pi/odrive_timing.json"

    with open(TIMING_DATA_PATH, "r") as file:
        TIMING_DATA = json.loads(file.read())

    NUM_STRINGS = 6
    STRINGS = [0, 1, 2, 3, 4, 5]

    NUM_ROWS = 4
    ROWS = [0, 1, 2, 3]

    NUM_PISTONS = NUM_STRINGS * NUM_ROWS

    REAR_STRING_NOTES = [40, 45, 50, 55, 59, 64]

    _ALL_PISTONS = []
    for row in ROWS:
        for string in STRINGS:
            _ALL_PISTONS.append(Piston(row, string))
    ALL_PISTONS = tuple(_ALL_PISTONS)

    MUTE_DELAY = 0.1

    # recalculate odrive timings after editing any of these values!
    MOTOR_VEL_GAIN = 0.0005
    MOTOR_POS_GAIN = 30
    MOTOR_VEL_LIMIT = 1000000
    MOTOR_CURR_LIMIT = 12
    MOTOR_POS_TOLERANCE = 1500

    MOTOR_HOME_VEL = 30000
    MOTOR_HOME_EXPECTED_DISTANCE = 83000
    MOTOR_HOME_DELAYS = 0.5
    MOTOR_HOME_TOLERANCE = 200

    REQUIRED_CALLABLES = ["set_pistons"]
    COMMON_SERIAL_MASTER = None

    def __init__(self, emulate_motor=False, emulate_pistons=False, arduino_address=16, midi_device=None,
                 emulate_hardware=False):
        """
        A Guitar is used to play notes from a Song using a motor and pistons connected to an Arduino over RS485
        A Guitar can emulate its motor, which uses simple linear interpolation and saved timing data
        A Guitar can emulate its pistons, which can send played notes to a specified midi_device

        :param emulate_motor: Whether to emulate ODrive motor or not
        :param emulate_pistons: Whether to emulate pistons or send commands to Arduino
        :param arduino_address: Address of piston Arduino on RS485
        :param midi_device: This may specify a MIDI device to send MIDI messages to (in parallel with pistons)
        :param emulate_hardware: If True, makes emulate_motor and emulate_pistons True
        """

        self.states = [
            HardwareState(0, self, 1, 10726, 0, skip_row=2),
            HardwareState(1, self, 2, 17537, 0, skip_row=1),
            HardwareState(2, self, 3, 29372, 0, skip_row=1),
            HardwareState(3, self, 3, 31166, 0, skip_row=2),
            HardwareState(4, self, 3, 34653, 0, skip_row=0),
            HardwareState(5, self, 4, 42142),
            HardwareState(6, self, 5, 50775),
            HardwareState(7, self, 6, 58205),
            HardwareState(8, self, 7, 67087),
            HardwareState(9, self, 8, 74217),
            HardwareState(10, self, 9, 78251),
        ]

        self.notes = set()  # all notes playable by guitar
        for state in self.states:
            for note in state.notes:
                self.notes.add(note)

        self.min_note = min(self.notes)
        self.max_note = max(self.notes)

        self.note_state_cache = {}
        for note in self.notes:
            states = []
            for state in self.states:
                if note in state.notes:
                    states.append(state)
            self.note_state_cache[note] = tuple(states)

        # positions != last_values to force retransmission
        self.last_out = None
        self.current_pistons = []
        self.current_state = self.states[-1]  # hardware state
        self.desired_state = self.current_state

        self.emulate_pistons = emulate_pistons or emulate_hardware
        if self.emulate_pistons:
            class EmulatedSerial:
                status = 0

            class EmulatedArduino:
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

        self.extend_pistons([])

        self.emulate_motor = emulate_motor or emulate_hardware
        if self.emulate_motor:
            print("Using Emulated ODrive Axis")
            class EmulatedODriveAxis(object):
                def __init__(self, guitar):
                    self.guitar = guitar
                    self.moving_from = 0
                    self.moving_to = 0
                    self.movement_duration = 0
                    self.movement_start_time = time()

                def go_to(self, pos, tolerance, blocking=False):
                    try:
                        self.moving_from = self.get_pos()
                        self.moving_to = pos
                        self.movement_duration = Guitar.TIMING_DATA[self.guitar.current_state.id][
                            self.guitar.desired_state.id]
                        self.movement_start_time = time()
                        print("Emulated go_to {} in {}".format(pos, self.movement_duration))
                        if blocking:
                            sleep(self.movement_duration)
                    except IndexError or ValueError:
                        print("goto time lookup failed")

                def is_within(self, pos, tolerance):
                    return abs(self.get_pos() - pos) < tolerance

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
            self.motor.set_vel_gain(Guitar.MOTOR_VEL_GAIN)
            self.motor.set_pos_gain(Guitar.MOTOR_POS_GAIN)
            self.motor.set_vel_limit(Guitar.MOTOR_VEL_LIMIT)
            if not self.motor.axis.motor.is_calibrated:
                print("Calibrating ODrive Stepper...")
                self.motor.calibrate()
            print("Homing...")

            success = False
            while not success:
                success = self.motor.home_with_vel(Guitar.MOTOR_HOME_VEL,
                                                   length=Guitar.MOTOR_HOME_EXPECTED_DISTANCE,
                                                   tolerance=Guitar.MOTOR_HOME_TOLERANCE,
                                                   delay=Guitar.MOTOR_HOME_DELAYS)

            self.motor.set_curr_limit(Guitar.MOTOR_CURR_LIMIT)

        self.midi_device = midi_device

        self.go_to_safe_state()
        # putting unnecessary delays in your code is a great way to be able to improve performance in the future
        sleep(0.5)

        print("Guitar Ready.")

    def get_states_for_note(self, note):
        """
        States are generated and cached on __init__
        :param note: Note
        :return: List of HardwareStates that can produce this note
        """
        return self.note_state_cache[note]

    def update_pistons(self, values):
        """
        Set pistons to values
        :param values: list of booleans
        :return: None
        """
        if len(values) != Guitar.NUM_PISTONS:
            raise ValueError("Must set either all pistons, mute pistons, or playing pistons")

        # assemble bitmap
        out = 0
        for i in range(len(values)):
            out <<= 1
            out |= values[-(i + 1)]

        # avoid duplicate commands
        if out == self.last_out:
            return
        self.last_out = out

        # round number of bytes up
        bytes_out = out.to_bytes((Guitar.NUM_PISTONS + 7) // 8, byteorder="little")

        self.arduino.set_pistons(bytes_out, format_out=3)

    def extend_pistons(self, pistons):
        """
        Sets pistons as extended
        :param pistons: List of Piston objects to be extended
        """
        self.current_pistons = pistons

        pistons = [False] * Guitar.NUM_PISTONS
        for piston in self.current_pistons:
            index = Guitar.NUM_STRINGS * piston.row + piston.string
            pistons[index] = True
        self.update_pistons(pistons)

    def set_state(self, state, blocking=True):
        """
        Make Guitar go to a certain HardwareState
        :param blocking: should we wait for motor to reach position
        :param state: HardwareState to go to
        :return: None
        """
        self.extend_pistons([])
        self.desired_state = state

        if not self.motor.is_within(state.motor_position, Guitar.MOTOR_POS_TOLERANCE):
            self.extend_pistons([])
            self.motor.go_to(state.motor_position, Guitar.MOTOR_POS_TOLERANCE, blocking=blocking)

        self.current_state = state

    def play_node(self, node):
        """
        Play a conductor.PathNode by setting the state, then extending the correct pistons
        If midi_device is defined, this also sends the appropriate MIDI messages
        :param node: PathNode to play
        """
        state = node.state
        self.set_state(state, blocking=True)

        current_notes = node.notes
        self.extend_pistons(state.get_pistons_for_notes(current_notes))

        if self.midi_device:
            self.send_midi(current_notes, node.previous_notes, guitar_channel=node.guitar_channel)

    def send_midi(self, current_notes, previous_notes, guitar_channel=0):
        """
        Sends midi messages to guitar_channel based on the differences between current and previous notes
        :param current_notes: list of notes currently being played
        :param previous_notes: list of notes previously being played
        :param guitar_channel: MIDI channel to send notes
        """
        messages = []
        for note in previous_notes:
            if note not in current_notes:
                messages.append(mido.messages.Message("note_off",
                                                      note=int(note),
                                                      channel=guitar_channel))
        for note in current_notes:
            if note not in previous_notes:
                messages.append(mido.messages.Message("note_on",
                                                      note=int(note),
                                                      channel=guitar_channel,
                                                      velocity=127))

        self.midi_device.send_multiple(messages)

    def get_motor_position(self):
        """
        :return: Current motor position
        """
        return self.motor.get_pos()

    def go_to_safe_state(self):
        """
        Go to a HardwareState that is considered a safe place to stop
        """
        if self.midi_device:
            self.midi_device.send(mido.Message("reset"))
            self.midi_device.send(mido.Message("stop"))
        self.set_state(self.states[4], blocking=True)


def cycle_pistons(guitar, t=1.0):
    """
    Extends each piston on the guitar, one at a time
    :param guitar:
    :param t:
    """
    pistons = [False] * Guitar.NUM_PISTONS
    for i in range(Guitar.NUM_PISTONS):
        pistons[i] = True
        guitar.update_pistons(pistons)
        sleep(t / 2)
        pistons[i] = False
        guitar.update_pistons(pistons)
        sleep(t / 2)


def find_states(guitar, t=0.2):
    """
    Used to get motor positions for new HardwareStates.
    Cycles pistons so you can hear which sound bad
    :param guitar:
    :param t:
    """
    guitar.motor.set_current(0)
    while True:
        c = input()
        print("Pos:", guitar.get_motor_position())
        if c == "careful":
            cycle_pistons(guitar, t * 5)
        elif c == "end":
            break
        else:
            cycle_pistons(guitar, t)


def cycle_states(guitar, t=0.2):
    """
    Cycle pistons on each state for testing
    :param guitar:
    :param t:
    """
    for state in guitar.states:
        guitar.set_state(state, blocking=True)
        cycle_pistons(guitar, t)


def time_states(guitar, t=0.25):
    """
    IMPORTANT!
    Calculates how long it takes to move between each pair of HardwareStates
    This information is saved to odrive_timing.json and is used to inform the pathfinding system and in emulation
    Run this whenever you make a change to the motor settings, and be sure to download the new file from the pi.
    :param guitar:
    :param t:
    :return:
    """
    ids = list(state.id for state in guitar.states)
    timing_data = [[0 for _ in range(max(ids) + 1)] for _ in range(max(ids) + 1)]
    for from_state in guitar.states:
        for to_state in guitar.states:
            guitar.set_state(from_state, blocking=True)
            sleep(t)
            start_time = time()
            guitar.set_state(to_state, blocking=True)
            total_time = time() - start_time
            sleep(t)
            print("From {} to {} takes {}".format(from_state, to_state, total_time))
            timing_data[from_state.id][to_state.id] = total_time

    with open(Guitar.TIMING_DATA_PATH, "w") as f:
        f.write(json.dumps(timing_data))


if __name__ == "__main__":
    g = Guitar()
    time_states(g)
