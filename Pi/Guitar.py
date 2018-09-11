from Communication import SerialMaster, Arduino


class Guitar():
    NUM_PISTONS=18
    
    def __init__(self, arduino_address):
        self.serial = SerialMaster()
        self.arduino = Arduino(self.serial, arduino_address)
        # TODO: check that arduino has correct callables
        

    def set_pistons(self, values):
        if len(values) != Guitar.NUM_PISTONS:
            raise ValueError("Must set all pistons")
            
        out = 0
        for i in range(Guitar.NUM_PISTONS):
            out <<= 1
            out |= values[i]
            
        print("Setting pistons: {0:b}".format(out))
            
        bytes_out = out.to_bytes((Guitar.NUM_PISTONS + 7) // 8 , byteorder="little")
        
        print(bytes_out)
        
        self.arduino.set_pistons(bytes_out)
        
          
g = Guitar(15)
g.set_pistons([False, False] * 9)

