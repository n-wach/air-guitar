#include "SerialSlave.h"

#define ADDRESS 16
#define NUM_PISTONS 24

byte pistonPinMap[] = 
   { 9,  4,  6,  7, 26, 28, 
    10,  3, 15, 53, 27, 25, 
    19, 12, 44, 11,  5, 45,
    65, 18, 64, 62,  2, 63};

   
byte oldPistonPinMap[] = 
   {45, 5, 44, 63, 65, 19, 
    4, 62, 53, 2, 64, 11, 
    7, 12, 18, 15, 3, 6,
   10, 9, 25, 26, 27, 28};

/* Index->Physical location map:
 * 
 * Top
 * [ 0,  1,  2,  3,  4,  5]
 * [ 6,  7,  8,  9, 10, 11]
 * [12, 13, 14, 15, 16, 17]
 * Bottom
 * 
 * Mute strings:
 * [ 18, 19, 20, 21, 22, 23]
 */
#include <SoftwareSerial.h>

SoftwareSerial midiSerial(24, 23);

void setup() {
  serialSlave.open(115200, ADDRESS, 40);
  for(int i = 0; i < NUM_PISTONS; i++){
    pinMode(pistonPinMap[i], OUTPUT);
  }
  pinMode(24, OUTPUT);
  pinMode(23, OUTPUT);
  Serial.begin(9600);
  midiSerial.begin(31250);
}

void loop() {

}

Callable callables[] = {
  {"set_pistons", setPistons},
  {"set_pin", setPin},
  {"forward_midi", forwardMidi},
  {"reset_midi", resetMidi}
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
      if(i * 8 + b > NUM_PISTONS) {
        break;
      }
      byte mask = 1 << b;
      currentBit = (mask & currentByte) > 0;
      digitalWrite(pistonPinMap[b + i*8], currentBit);
    }
  }
}

void forwardMidi(byte dataLength, byte *dataArray) {
  for(int i = 0; i < dataLength; i++) {
    midiSerial.write(dataArray[i]);
  }
}

void resetMidi(byte byteLength, byte *dataArray) {
  for(byte channel = 0; channel < 16; channel++) {
    midiSerial.write((byte)(0b10110000 | channel)); //channel mode message
    midiSerial.write((byte)(120)); // all sounds off
    midiSerial.write((byte)(0)); //
  }
}

