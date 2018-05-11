#include "states.h"

namespace PISTON {

int pistonList[] = {0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18};

int aChord[] = {0,0,1};

void setup() {
  for(int i = 0; i <= sizeof(pistonList); i++){
    pinMode(pistonList[i], OUTPUT);
  }
  
  Serial.begin(9600);
}

void enter() {
  Serial.print("In Piston Class");

  
}

void loop() {

}

void events::firePiston(){

  digitalWrite(10, HIGH);
  //manager.updateValue(tablet::pistonNum, true);
}

void exit() {

}

}
