#pragma once

#include <Manager.h>

namespace IDLE {

__attribute__((weak)) void setup();
__attribute__((weak)) void enter();
__attribute__((weak)) void loop();
void event(uint8_t);
__attribute__((weak)) void exit();



namespace events {

}
}

namespace PISTON {

__attribute__((weak)) void setup();
__attribute__((weak)) void enter();
__attribute__((weak)) void loop();
void event(uint8_t);
__attribute__((weak)) void exit();

namespace tablet {
extern RemoteValue<0, bool> pistonNum;
namespace events {

}
}

namespace events {
void firePiston();
}
}



enum State {
  STATE_IDLE,
  STATE_PISTON
};

extern MasterManager<State, 2, 0> manager;
