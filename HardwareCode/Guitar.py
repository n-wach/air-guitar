#import Stepper
import Chord

class Guitar:
	global chordList
	
	
	def __init__(self, **kwargs):
#		self.carriageMoverStepper = Stepper.Stepper(port = kwargs.get("carriageStepperPort", 0))
		self.chordList = []
		self.chordList.append(kwargs.get("chords", None))
	
	
	def playChord(self, chord):
		pass
		#needs implementation
		
	def sendChordToPlayArduino(self, chord):
		pass
	
	
	def moveCarriage(self, chordBeingPlayed):
		self.carriageMoverStepper.goTo(chordBeingPlayed.getCarriagePosition())
	
	
	def homeGuitar(self):
		self.carriageMoverStepperGoUntilPress(1,0, 1000)
		self.carriageMoverStepper.hardStop()
		self.carriageMoverStepper.setAsHome()
	
	
	def disableGuitar(self):
		self.carriageMoverStepper.free()
