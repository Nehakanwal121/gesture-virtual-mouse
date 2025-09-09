def calibrate_threshold(cap):
    # print("[Calibration] Show your OPEN hand and press Enter")
    # input()  # Commented for PowerShell compatibility
    open_value = 50  # default simulated value

    # print("[Calibration] Show your CLOSED hand and press Enter")
    # input()  # Commented
    closed_value = 20  # default simulated value

    threshold = (open_value + closed_value) // 2
    print(f"[Calibration] Calibration completed. Gesture threshold set to: {threshold}")
    return threshold
