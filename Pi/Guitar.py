from SerialMaster import Arduino, SerialMaster


class Guitar():
    def __init__(self):
        self.serial = SerialMaster()
        self.arduino = Arduino(self.serial, 1)



