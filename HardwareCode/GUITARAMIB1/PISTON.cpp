#include "states.h"

namespace PISTON {

//List of piston ports
int pistonList[] = {0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18};

void setup() {
  //Make all of the associated piston ports to be outputs
  for(int i = 0; i <= sizeof(pistonList); i++){
    pinMode(pistonList[i], OUTPUT);
  }
  
  Serial.begin(9600);
}

void enter() {
  Serial.println("In Piston Class");
}

void loop() {
}

//Reads encodedChord value unpacks it and if it is 1 fires the piston
void events::firePiston(){
  for(int i = 0; i < 18; i++){
    if((encodedChord.value >> i) & 1 == 1){
      digitalWrite(i, HIGH);
    }
  }
  delay(10);

  for(int i = 0; i < 18; i++){
    digitalWrite(i, LOW); 
  }
}

void exit() {
  Serial.println("Exiting Piston class");
}

}
