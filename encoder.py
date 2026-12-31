import pandas as pd
from sklearn.preprocessing import LabelEncoder

# Load preprocessed dataset
df = pd.read_csv("dataset/Crop and fertilizer dataset.csv")

# Create encoders
soil_encoder = LabelEncoder()
crop_encoder = LabelEncoder()
fert_encoder = LabelEncoder()

# Fit encoders
soil_encoder.fit(df["Soil_color"])
crop_encoder.fit(df["Crop"])
fert_encoder.fit(df["Fertilizer"])

# Encode function
def encode_input(soil, crop, fertilizer):

    soil_encoded = soil_encoder.transform([soil])[0]
    crop_encoded = crop_encoder.transform([crop])[0]
    fert_encoded = fert_encoder.transform([fertilizer])[0]

    return soil_encoded, crop_encoded, fert_encoded