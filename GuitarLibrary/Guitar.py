import Stepper
import Chord

class Guitar:
	
	fooChord = Chord.Chord((1,1) (2,2))
	
	#implement list of chords able to be played
	chordList = [fooChord]
	
	
	def __init__(self, **kwargs):
		self.carriageMoverStepper = Stepper.Stepper(kwargs.get("carriageStepperPort", 0))
	
	def playChord(self, chord):
		#needs implementation
	
	def sendChordToPlayArduino(self, chord):
		pass
		#implementation of calling an event on Arduino here
	
	def moveCarriage(self, chordBeingPlayed):
		self.carriageMoverStepper.goTo(chordBeingPlayed.getCarriagePosition())
		
	def homeGuitar(self):
		self.carriageMoverStepperGoUntilPress(1,0, 1000)
		self.carriageMoverStepper.setAsHome()
	
	
	def disableGuitar(self):
		self.carriageMoverStepper.free()
