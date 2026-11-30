import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.log import LogConfig
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
from cflib.positioning.motion_commander import MotionCommander

URI = "radio://0/80/2M/EE5C21CF09"
HEIGHT = 0.30        # m, hover height
DISTANCE = 0.30      # m, forward move
SPEED = 0.10         # m/s for the forward move
LAND_SPEED = 0.10    # m/s, slower than default = softer landing

cflib.crtp.init_drivers()

# What we want the drone to send back, 10 times a second
log = LogConfig(name="Flight", period_in_ms=100)
log.add_variable("stateEstimate.x", "float")
log.add_variable("stateEstimate.y", "float")
log.add_variable("stateEstimate.z", "float")
log.add_variable("kalman.varPX", "float")      # uncertainty of x
log.add_variable("motion.shutter", "uint16_t") # Flow Deck exposure (dark = higher)
log.add_variable("motion.squal", "uint8_t")    # Flow Deck surface quality
# 4 floats + 2 + 1 = 19 bytes, fits in one log packet (max 26)


def print_data(timestamp, d, logconf):
    """Called in the background every time a packet arrives, even while flying."""
    print(f"x={d['stateEstimate.x']:6.2f}  y={d['stateEstimate.y']:6.2f}  "
          f"z={d['stateEstimate.z']:5.2f}  varPX={d['kalman.varPX']:.5f}  "
          f"shutter={d['motion.shutter']:5d}  squal={d['motion.squal']:3d}")


try:
    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache="./cache")) as scf:
        cf = scf.cf
        print("Initial guess:", cf.param.get_value("kalman.initialX"),
              cf.param.get_value("kalman.initialY"), cf.param.get_value("kalman.initialZ"))

        cf.param.set_value("kalman.resetEstimation", "1")   # clear old estimate
        time.sleep(0.1)
        cf.param.set_value("kalman.resetEstimation", "0")   # start again

        # start streaming data in the background
        cf.log.add_config(log)
        log.data_received_cb.add_callback(print_data)
        log.start()

        print("--- waiting 2 s for the estimate to settle (on the ground)")
        time.sleep(2.0)

        with MotionCommander(scf, default_height=HEIGHT) as mc:   # take off to 0.30 m here
            print(f"--- airborne, hovering 2 s at {HEIGHT:.2f} m")
            time.sleep(2.0)

            print(f"--- moving {DISTANCE:.2f} m forward")
            mc.forward(DISTANCE, velocity=SPEED)
            time.sleep(1.0)                                     # let it settle

            print("--- landing")
            mc.land(velocity=LAND_SPEED)

        log.stop()
        print("--- landed, done")

except KeyboardInterrupt:
    print("\nStopped (Ctrl+C) - the drone lands automatically when leaving the 'with' block")