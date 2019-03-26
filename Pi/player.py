import mido
from time import sleep, time

# this file plays MIDI files of almost any complexity in real time with accurate timing

with mido.open_output(mido.get_output_names()[0]) as o:
    mf = mido.MidiFile("../MidiFiles/" + input("Song?"))

    tempo = 500000  # default MIDI tempo
    ticks_per_beat = mf.ticks_per_beat

    start = time()
    position = 0

    for msg in mido.merge_tracks(mf.tracks):

        if msg.type == "set_tempo":
            tempo = msg.tempo

        duration = tempo * msg.time / ticks_per_beat / 1000000  # to seconds

        position += duration

        sleep(max(0, (start + position) - time()))

        if not isinstance(msg, mido.MetaMessage):
            o.send(msg)

        print(msg)


