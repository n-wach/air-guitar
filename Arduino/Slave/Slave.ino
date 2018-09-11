#include "SerialSlave.h"

#define ADDRESS 15

void setup() {
  serialSlave.open(9600, ADDRESS, 40);
}

void loop() {
  
}

Func sayHi;

Callable callables[] = {
  {"set_pistons", setPistons},
};

byte numberOfExternalCallables = sizeof(callables) / sizeof(Callable);


void sayHi(byte dataLength, byte *dataArray) {
  returns("I can say hi!");
}
