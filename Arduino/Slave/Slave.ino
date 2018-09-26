#include "SerialSlave.h"

#define ADDRESS 15

byte pistonPinMap[] = 
   {2, 64, 44, 63, 45, 62, 
    7, 18,  6, 19,  5, 65, 
    4,  3, 12, 53, 11, 15};
/* Index->Physical location map:
 * 
 * Top
 * [ 0,  1,  2,  3,  4,  5]
 * [ 6,  7,  8,  9, 10, 11]
 * [12, 13, 14, 15, 16, 17]
 * Bottom
 * 
 * Mute strings:
 * [ 0,  1,  2,  3,  4,  5]
 */

byte mutePistonPinMap[] = {10, 9, 10, 9, 10, 9};

void setup() {
  serialSlave.open(9600, ADDRESS, 40);
  for(int i = 0; i < 18; i++){
    pinMode(pistonPinMap[i], OUTPUT);
  }
  pinMode(9, OUTPUT);
  pinMode(10, OUTPUT);
  Serial.begin(9600);
}

void loop() {

}

Callable callables[] = {
  {"set_pistons", setPistons},
  {"set_pin", setPin},
  {"set_muted", setMuteBar},
};

byte numberOfExternalCallables = sizeof(callables) / sizeof(Callable);

void setPin(byte dataLength, byte *data) {
  byte pin = data[0];
  byte value = data[1];
  pinMode(pin, OUTPUT);
  digitalWrite(pin, value);
}

void setPistons(byte dataLength, byte *dataArray) {
  for(int i = 0; i < dataLength; i++){
    byte currentByte = dataArray[i];
    bool currentBit;
    for(int b = 0; b < 8; b++) {
      if(i * 8 + b > sizeof(pistonPinMap)) {
        break;
      }
      byte mask = 1 << b;
      currentBit = (mask & currentByte) > 0;
      digitalWrite(pistonPinMap[b + i*8], currentBit);
    }
  }
}

void setMuteBar(byte dataLength, byte *dataArray) {
  digitalWrite(9, dataArray[0]);
  digitalWrite(10, dataArray[0]);
}


//turns on specified piston and turns off mute piston that corresponds to that piston

void setPiston(byte pistonNumber, boolean desiredState) {
  digitalWrite(pistonPinMap[pistonNumber], desiredState);
  //digitalWrite(mutePistonPinMap[pistonNumber % 6], !desiredState);
}
