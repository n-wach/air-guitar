#include "SerialSlave.h"

#define ADDRESS 15

byte pistonPinMap[] = {1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19};
byte mutePistonPinMap[] = {20, 21, 22, 23, 24, 25};

void setup() {
  serialSlave.open(9600, ADDRESS, 40);
  for(int i = 0; i < 18; i++){
    pinMode(pistonPinMap[i], OUTPUT);
  }
}

void loop() {
  
}

Func sayHi;

Callable callables[] = {
  {"set_pistons", setPistons},
};

byte numberOfExternalCallables = sizeof(callables) / sizeof(Callable);


void setPistons(byte dataLength, byte *dataArray) {
  for(int i = 0; i < dataLength; i++){
    byte currentByte = dataArray[i];
    bool currentBit;
    for(int b = 0; b < 8; b++) {
      if(i * 8 + b > sizeof(pistonPinMap)) {
        break;
      }
      byte mask = 1 << b;
      currentBit = mask & currentByte > 0;
      setPiston(pistonPinMap[b + i*8], currentBit);
    }
  }
}


//turns on specified piston and turns off mute piston that corresponds to that piston

void setPiston(byte pistonNumber, boolean desiredState) {
  digitalWrite(pistonPinMap[pistonNumber], desiredState);
  digitalWrite(mutePistonPinMap[pistonNumber / 3], !desiredState);
}
