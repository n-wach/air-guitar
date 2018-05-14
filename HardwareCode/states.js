
var IDLE = {
  id: 0,
  master: {
    values: {
      
    },
    events: {
      
    }
  },
  tablet: {
    values: {
      
    },
    events: {
      
    }
  }
};
var STATE_IDLE = 0;
var PISTON = {
  id: 1,
  master: {
    values: {
      encodedChord: new HardwareValue(1, 0, Manager.TYPE_UINT32)
    },
    events: {
      firePiston: function firePiston() { manager.sendEvent(0, 1); }
    }
  },
  tablet: {
    values: {
      testVal: new LocalValue(0, Manager.TYPE_UINT16)
    },
    events: {
      
    }
  }
};
var STATE_PISTON = 1;

var STATES = {
  IDLE: IDLE,
  PISTON: PISTON
};
var manager = new Manager([IDLE, PISTON]);
