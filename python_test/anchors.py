import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.log import LogConfig
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
from cflib.crazyflie.syncLogger import SyncLogger

URI = "radio://0/80/2M/EE5C21CF09"
cflib.crtp.init_drivers()

log = LogConfig(name="Pos", period_in_ms=100)
log.add_variable("stateEstimate.x", "float")
log.add_variable("stateEstimate.y", "float")
log.add_variable("stateEstimate.z", "float")
log.add_variable("kalman.varPX", "float")      # uncertainty of x

try:
    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache="./cache")) as scf:
        cf = scf.cf
        print("Initial guess:", cf.param.get_value("kalman.initialX"), cf.param.get_value("kalman.initialY"), cf.param.get_value("kalman.initialZ"))

        cf.param.set_value("kalman.resetEstimation", "1")    # clear old estimete
        time.sleep(0.1)
        cf.param.set_value("kalman.resetEstimation", "0")    # start again 

        with SyncLogger(scf, log) as logger:
            
            for _, d, _ in logger:
                print(f"x={d['stateEstimate.x']:6.2f}  y={d['stateEstimate.y']:6.2f}  "
                    f"z={d['stateEstimate.z']:5.2f}   varPX={d['kalman.varPX']:.5f}")
except KeyboardInterrupt:
    print("\nStopped")