from modules.gesture_control import start_gestures, stop_gestures
from modules.voice_control import start_listening, get_command, execute_command

if __name__ == "__main__":
    start_gestures()
    start_listening()

    print("Gesture + Voice Mouse Control running. Say 'exit' or press 'q' in webcam window to stop.")

    try:
        while True:
            cmd = get_command()
            if cmd:
                execute_command(cmd)
                if cmd.lower() == "exit":
                    stop_gestures()
                    break
    except KeyboardInterrupt:
        stop_gestures()
        print("Stopped all modules.")
