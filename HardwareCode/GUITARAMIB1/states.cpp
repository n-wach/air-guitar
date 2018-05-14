#include "states.h"

static const StateInfo state_infos[2] = {
  {IDLE::setup, IDLE::enter, IDLE::exit, IDLE::loop, IDLE::event},
  {PISTON::setup, PISTON::enter, PISTON::exit, PISTON::loop, PISTON::event}
};

static const WireValue wire_values[1] = {
  {1, 0, sizeof(uint32_t), (Value<void*>*) &PISTON::encodedChord}
};

MasterManager<State, 2, 1> manager(0x6a4561f5, state_infos, wire_values, 0);

namespace IDLE {


void event(uint8_t ev) {
  switch (ev) {
  
  default:
    break;
  }
}


}
namespace PISTON {
Value<uint32_t> encodedChord;

void event(uint8_t ev) {
  switch (ev) {
  case 0:
    events::firePiston();
    break;
  default:
    break;
  }
}

namespace tablet {
RemoteValue<0, uint16_t> testVal(0);
namespace events {

}
}
}

