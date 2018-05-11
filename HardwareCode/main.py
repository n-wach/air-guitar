import Guitar 
import Chord
import sys

sys.path.insert(0, 'HardwareCode/')
import Manager

#declare and start the Manager to communicate with Arduino
man = Manager.Manager()
man.start()

aChord = [5,6,7]
bChord = Chord.Chord((5,5), (6,6))

pistonStates = [0 for x in range(18)]

chordList = [aChord, bChord]

guitar = Guitar.Guitar(carriageStepperPort = 0, chords = chordList)


def firePistons(chord):
	encodedChord = 0
	
	for i in chord:
		encodedChord |= (2 ** i)
		man.set_value('encodedChord', encodedChord)

	man.set_state('PISTON')
	man.get_event('firePiston')
