from threading import Thread
from time import sleep, time

import mido
from pidev import Arduino, SerialMaster


class StandardizedMidiFile:
    """
    This class turns MIDI files into a consistent format:
     - Time is in seconds
     - Command alone describes on/off behaviour
    """
    def __init__(self, file_name):
        self.file_name = file_name
        self.raw_midi = mido.MidiFile(self.file_name)
        self.messages = []
        self.stop = False

    def play(self):
        tempo = 500000  # default MIDI tempo
        ticks_per_beat = self.raw_midi.ticks_per_beat
        # we only play the last track
        try:
            track = mido.merge_tracks(self.raw_midi.tracks)
        except TypeError:
            track = self.raw_midi.tracks[-1]

        last = time()
        for msg in track:
            duration = tempo * msg.time / ticks_per_beat / 1000000  # in seconds
            if msg.type == "set_tempo":
                tempo = msg.tempo
            sleep(max(duration - (time() - last), 0))
            midi_player.forward_midi(msg.bytes())
            if self.stop:
                print("stopping")
                midi_player.reset_midi()
                print("done!")
                break
            print("Playing msg", msg)
            last = time()


midi_player = Arduino(SerialMaster(), 16)
midi_player.forward_midi(mido.Message("note_on", note=50).bytes())
sleep(0.5)
midi_player.reset_midi()


if __name__ == "__main__":
    while True:
        i = input("Song? ")
        if i == "":
            break
        try:
            file = "../MidiFiles/" + i
            s = StandardizedMidiFile(file)
            Thread(target=s.play).start()
            input("Press enter to stop")
            s.stop = True
        except KeyboardInterrupt:
            continue
        except FileNotFoundError:
            continue
