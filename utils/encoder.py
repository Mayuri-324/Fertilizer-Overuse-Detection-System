def encode_input(soil, crop, fertilizer):

    soil_map = {"Black":0, "Red":1, "Clay":2}
    crop_map = {"Wheat":0, "Rice":1, "Maize":2}
    fert_map = {"Urea":0, "DAP":1, "NPK":2}

    return soil_map[soil], crop_map[crop], fert_map[fertilizer]