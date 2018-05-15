class Chord:
	
	#cPosition should be position of carriage to be moved by stepper motor
	#pistons should be an array of the associated pistons to be fired for each chord
	def __init__(self, **kwargs):
		self.pistonsList = kwargs.get("pistons", [0,0,0,0,])
		self.carriagePosition = kwargs.get("carriagePosition", 0)
		
	def getCarriagePosition(self):
		return self.carriagePosition
	
	def getPistonsList(self):
		return self.pistonsList
