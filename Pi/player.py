from time import sleep, time

import mido

from Pi.hardware import MidiDevice

"""
Demonstration of how to play MIDI files with proper timing
"""

USE_ARDUINO = False  # uses your computer's MIDI synth if False


if USE_ARDUINO:
    import pidev
    device = MidiDevice(pidev.Arduino(pidev.SerialMaster(baud=115200), 16))
else:
    device = MidiDevice(mido.open_output(mido.get_output_names()[0]))

device.reset()

try:
    messages = []

    mf = mido.MidiFile("../MidiFiles/" + input("Song?"))

    tempo = 500000  # default MIDI tempo
    ticks_per_beat = mf.ticks_per_beat

    start = time()
    position = 0

    print("updating times")
    for msg in mido.merge_tracks(mf.tracks):
        if msg.type == "set_tempo":
            tempo = msg.tempo

        msg.time = tempo * msg.time / ticks_per_beat / 1000000  # to seconds
        if not isinstance(msg, mido.MetaMessage):
            messages.append(msg)

    print("playing")
    device.send_timed(messages)

finally:
    sleep(0.1)
    device.reset()

