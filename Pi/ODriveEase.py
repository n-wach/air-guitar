import time

import odrive
from odrive.enums import *

# Used to make using the ODrive easier Version 1.2.2
# Last update October 18, 2018 by Blake Lazarine

odrv0 = None

def find_odrive():
    global odrv0
    if odrv0 is None:
        print('ODrive Ease Lib 1.2.2')
        odrv0 = odrive.find_any()
    return odrv0


class ODrive_Axis(object):

    def __init__(self, axis):
        self.axis = axis
        self.zero = 0
        self.axis.controller.config.vel_limit = 20000

    def calibrate(self):
        self.axis.requested_state = AXIS_STATE_FULL_CALIBRATION_SEQUENCE
        while self.axis.current_state != AXIS_STATE_IDLE:
            time.sleep(0.1)

    def set_vel(self, vel):
        self.axis.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
        self.axis.controller.config.control_mode = CTRL_MODE_VELOCITY_CONTROL
        self.axis.controller.vel_setpoint = vel

    def set_vel_limit(self, vel):
        self.axis.controller.config.vel_limit = vel

    def get_vel_limit(self):
        return self.axis.controller.config.vel_limit

    def set_zero(self, pos):
        self.zero = pos

    def get_pos(self):
        return self.axis.encoder.pos_estimate - self.zero

    def get_raw_pos(self):
        return self.axis.encoder.pos_estimate

    def set_pos(self, pos):
        desired_pos = pos + self.zero
        self.axis.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
        self.axis.controller.config.control_mode = CTRL_MODE_POSITION_CONTROL
        self.axis.controller.pos_setpoint = desired_pos

    def set_curr_limit(self, val):
        self.axis.motor.config.current_lim = val

    def get_curr_limit(self):
        return self.axis.motor.config.current_lim

    def set_current(self, curr):
        self.axis.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
        self.axis.controller.config.control_mode = CTRL_MODE_CURRENT_CONTROL
        self.axis.controller.current_setpoint = curr

    def get_vel(self):
        return self.axis.encoder.pll_vel

    def set_pos_gain(self, val):
        self.axis.controller.config.pos_gain = val

    def get_pos_gain(self):
        return self.axis.controller.config.pos_gain

    def set_vel_gain(self, val):
        self.axis.controller.config.vel_gain = val

    def get_vel_gain(self):
        return self.axis.controller.config.vel_gain

    def set_vel_integrator_gain(self, val):
        self.axis.controller.config.vel_integrator_gain = val

    def get_vel_integrator_gain(self):
        return self.axis.controller.config.vel_integrator_gain

    def is_busy(self):
        if (abs(self.get_vel())) > 500:
            return True
        else:
            return False

    # method to home ODrive using where the chassis is mechanically stopped
    # length is expected length of the track the ODrive takes
    # set length to -1 if you do not want the ODrive to check its homing
    # direction = 1 or -1 depending on which side of the track you want home to be at
    # use direction = 1 if you want the track to be of only positive location values
    def home(self, current1, current2, length=-1, tolerance=200, direction=1):
        self.set_current(current1 * -1 * direction)
        print('here')
        time.sleep(2)
        print('there')
        while self.is_busy():
            pass

        time.sleep(.2)

        self.set_zero(self.get_raw_pos())
        print(self.get_pos())

        time.sleep(2)

        if not length == -1:
            self.set_current(current2 * 1 * direction)
            time.sleep(2)
            while self.is_busy():
                pass

            # end pos should be length
            if abs(self.get_pos() - length) > tolerance:
                print('ODrive could not home correctly')
                # maybe throw a more formal error here
                return False

        self.set_pos(0)
        print('ODrive homed correctly')
        return True



if __name__ == "__main__":
    print(odrv0)
    print('Calibrating...')
    ax = ODrive_Axis(odrv0.axis1)
    ax.calibrate()
    print('Calibration complete')
    ax.home(6, 2, 75770)


