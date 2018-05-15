import Guitar 
import Chord
import sys

sys.path.insert(0, '../HardwareCode/')
import Manager

#declare and start the Manager to communicate with Arduino
man = Manager.Manager()
man.start()
man.set_state('PISTON')

#pistons to be fired for each chord
bChord = Chord.Chord(carriagePosition = 1, pistons = [0,1,2,3,4])

pistonStates = [0 for x in range(18)]

#~ guitar = Guitar.Guitar(carriageStepperPort = 0, chords = chordList)

def firePistons(chord):
    encodedChord = 0
    
    for i in chord.getPistonsList():
        encodedChord |= (2 ** i)
    man.set_value("encodedChord", encodedChord)

    man.set_event('firePiston')
    
firePistons(bChord)
