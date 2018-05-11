import Guitar 
import Chord
import Manager

man = Manager.Manager()
man.start()

aChord = Chord.Chord((0,0), (0,1))
bChord = Chord.Chord((5,5), (6,6))

chordList = [aChord, bChord]

guitar = Guitar.Guitar(carriageStepperPort = 0, chords = chordList)

man.set_state('PISTON')
man.get_event('firePiston')
