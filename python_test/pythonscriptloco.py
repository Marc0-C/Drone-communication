import time
from statistics import median
import cflib.crtp                                            # cflib’s communication layer
from cflib.crazyflie import Crazyflie                        # object that represents the drone 
from cflib.crazyflie.log import LogConfig                    # telemetry
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie      # waits for synchronisation
from cflib.positioning.motion_commander import MotionCommander
from cflib.utils import uri_helper
# Replace with your laboratory-assigned radio URI.
#URI = "radio://0/80/2M/EE5C21CF09"
"""
cflib.crtp.init_drivers()                                    # start drivers so cflib finds the radio
with SyncCrazyflie(URI, cf=Crazyflie(rw_cache="./cache")) as scf:# creates drone object and connects it withthe adress # opens radio link and waits till connected
    print("Connected. Motors have not been commanded.")
    with MotionCommander(scf, default_height=0.15) as mc:
        time.sleep(1.0)  # Hovers at 15 cm for 2 seconds, then lands automatically

print("Disconnected")"""

URI = "radio://0/80/2M/EE5C21CF09"
FLY = False        # False = hand-held shutter test (motors off). True = flight test.
HEIGHT = 0.30      # m. Use the SAME height when holding it by hand and when flying.
STEP = 0.20        # m per movement

samples = []       # every log packet: (t, x, y, z, shutter, squal)
t0 = time.monotonic()


def on_data(timestamp, data, logconf):
    """Runs in the background every time a log packet arrives (10 per second)."""
    samples.append((time.monotonic() - t0,
                    data["stateEstimate.x"], data["stateEstimate.y"], data["stateEstimate.z"],
                    data["motion.shutter"], data["motion.squal"]))


def report(label, first):
    """Summarise the samples logged since index `first`."""
    chunk = samples[first:]
    if not chunk:
        print(f"{label:8s} no data")
        return
    shutter = [s[4] for s in chunk]
    dx = chunk[-1][1] - chunk[0][1]
    dy = chunk[-1][2] - chunk[0][2]
    print(f"{label:8s} moved dx={dx:+.2f} dy={dy:+.2f} m | z={chunk[-1][3]:.2f} m | "
          f"shutter median {median(shutter):.0f} (min {min(shutter)}, max {max(shutter)})")


cflib.crtp.init_drivers()                                    # start drivers so cflib finds the radio
with SyncCrazyflie(URI, cf=Crazyflie(rw_cache="./cache")) as scf:
    print("Connected.")

    # ---- set up logging: position + Flow Deck exposure, 10 times a second
    log = LogConfig(name="Test", period_in_ms=100)
    log.add_variable("stateEstimate.x", "float")
    log.add_variable("stateEstimate.y", "float")
    log.add_variable("stateEstimate.z", "float")
    log.add_variable("motion.shutter", "uint16_t")
    log.add_variable("motion.squal", "uint8_t")
    scf.cf.log.add_config(log)
    log.data_received_cb.add_callback(on_data)
    log.start()

    if not FLY:
        # ---- TEST 1: hand-held, motors off
        print("Hold the drone ~%.2f m above the floor. Move it over the marking, "
              "then over the background. Ctrl+C to stop." % HEIGHT)
        try:
            while True:
                time.sleep(0.5)
                if len(samples) >= 5:
                    last5 = [s[4] for s in samples[-5:]]
                    t, x, y, z, s, q = samples[-1]
                    print(f"shutter={s:5d}  median(last 5)={median(last5):7.1f}  "
                          f"squal={q:3d}  height={z:.2f} m") # shutter high value dark surface, low:bright 
        except KeyboardInterrupt:                            # squal:surface queality high good,low bad
            pass

    else:"""
        # ---- TEST 2: flight. Demonstrator approval, area clear!
        scf.cf.param.set_value("kalman.resetEstimation", "1")   # fresh position estimate
        time.sleep(0.1)
        scf.cf.param.set_value("kalman.resetEstimation", "0")
        time.sleep(2.0)

        with MotionCommander(scf, default_height=HEIGHT) as mc:  # takes off here
            time.sleep(2.0)                                   # settle after take-off
            i = len(samples); time.sleep(2.0); report("hover", i)

            i = len(samples); mc.forward(STEP); time.sleep(1.0); report("forward", i)
            i = len(samples); mc.back(STEP);    time.sleep(1.0); report("back", i)
            i = len(samples); mc.left(STEP);    time.sleep(1.0); report("left", i)
            i = len(samples); mc.right(STEP);   time.sleep(1.0); report("right", i)
        # leaving the block = automatic landing
    """
    log.stop()

print("Disconnected")
