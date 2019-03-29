import mido
from time import sleep, time

from Pi.hardware import MidiDevice

# this file plays MIDI files of almost any complexity
# in real time with accurate timing (at least on my desktop!)
with mido.open_output(mido.get_output_names()[0]) as o:
    d = MidiDevice(o)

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
    d.send_timed(messages)


