#include "SerialSlave.h"

#define ADDRESS 15

byte pistonPinMap[] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18};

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
  for(int i = 0; i < 18; i++){
    
  }
}
