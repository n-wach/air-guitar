#include "states.h"

static const StateInfo state_infos[2] = {
  {IDLE::setup, IDLE::enter, IDLE::exit, IDLE::loop, IDLE::event},
  {PISTON::setup, PISTON::enter, PISTON::exit, PISTON::loop, PISTON::event}
};

static const WireValue wire_values[0] = {
  
};

MasterManager<State, 2, 0> manager(0xc2e6223a, state_infos, wire_values, 0);

namespace IDLE {


void event(uint8_t ev) {
  switch (ev) {
  
  default:
    break;
  }
}


}
namespace PISTON {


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
RemoteValue<0, bool> pistonNum(0);
namespace events {

}
}
}

