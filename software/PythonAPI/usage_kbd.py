# flake8: noqa: E402, F401, E902, E501

import time
import msvcrt
from open_micro_stage_api import OpenMicroStageInterface

# create interface and connect
oms = OpenMicroStageInterface(show_communication=True, show_log_messages=True)
oms.connect("com6")

# run this once to calibrate joints
# for i in range(3): oms.calibrate_joint(i, save_result=True)

# starting coordinates (best-effort: try to read device state, otherwise assume 0.0)
x = y = z = 0.0
try:
    pos = oms.read_current_position()
    # `read_device_state_info` may return different formats; if it's a tuple/dict try to extract
    if isinstance(pos, (list, tuple)) and len(pos) >= 3:
        x = float(pos[0])
        y = float(pos[1])
        z = float(pos[2])
        print(f"Current pos {x:.3f}, {y:.3f}, {z:.3f}")
except Exception:
    pass

print("Controls: WASD for X/Y, Q/E for Z, Esc to exit. Step = 1.0 mm, feed = 1")
step = 1.0
feed = 10.0
positions = {str(i): None for i in range(10)}
save_mode = False
try:
    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch == "\x1b":  # ESC
                print("ESC pressed, exiting loop")
                break
            c = ch.lower()
            moved = False
            # save-mode: after pressing 'n' the next digit 0-9 saves current pos
            if c == 'n':
                save_mode = True
                print("Save mode: press slot key (0-9) to store current position")
                continue
                
            if c == "a":
                x -= step
                moved = True
                feed = 1.0
            elif c == "d":
                x += step
                moved = True
                feed = 1.0
            elif c == "w":
                y += step
                moved = True
                feed = 1.0
            elif c == "s":
                y -= step
                moved = True
                feed = 1.0
            elif c == "q":
                z -= step
                moved = True
                feed = 1.0
            elif c == "e":
                z += step
                moved = True
                feed = 1.0

            if c == "f":
                x -= step / 10
                moved = True
                feed = 0.1
            elif c == "h":
                x += step / 10
                moved = True
                feed = 0.1
            elif c == "t":
                y += step / 10
                moved = True
                feed = 0.1
            elif c == "g":
                y -= step / 10
                moved = True
                feed = 0.1
            elif c == "r":
                z -= step / 10
                moved = True
                feed = 0.1
            elif c == "y":
                z += step / 10
                moved = True
                feed = 0.1

            if c == "j":
                x -= step / 100
                moved = True
                feed = 0.01
            elif c == "l":
                x += step / 100
                moved = True
                feed = 0.01
            elif c == "i":
                y += step / 100
                moved = True
                feed = 0.01
            elif c == "k":
                y -= step / 100
                moved = True
                feed = 0.01
            elif c == "u":
                z -= step / 100
                moved = True
                feed = 0.01
            elif c == "o":
                z += step / 100
                moved = True
                feed = 0.01

            # digit handling: if in save_mode -> save, else recall
            elif '0' <= c <= '9':
                if save_mode:
                    positions[c] = (x, y, z)
                    print(f"Saved position to slot {c}: {x:.3f}, {y:.3f}, {z:.3f}")
                    save_mode = False
                else:
                    target = positions.get(c)
                    if target is None:
                        print(f"No position saved for slot {c}")
                    else:
                        x, y, z = target
                        try:
                            feed=1.0
                            oms.move_to(x, y, z, f=feed)
                            oms.wait_for_stop()
                            print(f"Moved to slot {c}: {x:.3f}, {y:.3f}, {z:.3f}")
                        except Exception as ex:
                            print(f"Error moving to slot {c}: {ex}")

            elif c == "m":
                print("Homing axes 0,1,2...")
                oms.home([0])
                oms.home([1])
                oms.home([2])

                try:
                    pos = oms.read_current_position()
                    if isinstance(pos, (list, tuple)) and len(pos) >= 3:
                        x = float(pos[0])
                        y = float(pos[1])
                        z = float(pos[2])
                        print(f"Homed to {x:.3f}, {y:.3f}, {z:.3f}")
                except Exception:
                    pass

            if moved:
                try:
                    oms.move_to(x, y, z, f=feed)
                    oms.wait_for_stop()
                    print(f"Moved to {x:.3f}, {y:.3f}, {z:.3f}")
                except Exception as ex:
                    print(f"Error moving: {ex}")

        else:
            time.sleep(0.01)
finally:
    try:
        oms.wait_for_stop()
    except Exception:
        pass
    if hasattr(oms, "disconnect"):
        try:
            oms.disconnect()
        except Exception:
            pass
