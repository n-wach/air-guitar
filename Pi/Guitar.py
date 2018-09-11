#from SerialMaster import Arduino, SerialMaster


class Guitar():
    NUM_PISTONS=18
    
    def __init__(self, arduino_address):
        # self.serial = SerialMaster()
        # self.arduino = Arduino(self.serial, arduino_address)
        # TODO: check that arduino has correct callables
        pass

    def set_pistons(self, values):
        if len(values) != Guitar.NUM_PISTONS:
            raise ValueError("Must set all pistons")
            
        out = 0
        for i in range(Guitar.NUM_PISTONS):
            out <<= 1
            out |= values[i]
            
        print("Setting pistons: {0:b}".format(out))
            
        bytes_out = out.to_bytes((Guitar.NUM_PISTONS + 7) // 8 , byteorder="little")
        
        self.arduino.set_pistons(bytes_out)
        
        
        
g = Guitar(1)
g.set_pistons([True, False] * 9)

