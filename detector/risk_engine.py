def calculate_risk(camera_found, suspicious_devices):
    score = 0

    if camera_found:
        score += 70

    score += suspicious_devices * 10

    if score > 100:
        score = 100

    return score