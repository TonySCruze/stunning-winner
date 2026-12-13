HOLD = False


def allow_training():
    if HOLD:
        raise RuntimeError("Developmental training paused by owner. Preserve LIFE-19 day 72.")
