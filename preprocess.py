# Phase II: Complete Data Preprocessing & Feature Engineering

import pandas as pd
from sklearn.preprocessing import LabelEncoder

# Step 1: Load raw dataset
df = pd.read_csv("dataset/Crop and fertilizer dataset.csv")

# Step 2: Remove unnecessary columns
columns_to_remove = ['District_Name', 'Link']
for col in columns_to_remove:
    if col in df.columns:
        df = df.drop(col, axis=1)

# Step 3: Handle missing values
# Numeric columns → fill with mean
numeric_cols = ['Nitrogen', 'Phosphorus', 'Potassium', 'pH', 'Rainfall', 'Temperature']
for col in numeric_cols:
    if col in df.columns:
        df[col] = df[col].fillna(df[col].mean())

# Categorical columns → fill with 'Unknown'
categorical_cols = ['Soil_color', 'Crop', 'Fertilizer']
for col in categorical_cols:
    if col in df.columns:
        df[col] = df[col].fillna('Unknown')

# Step 4: Create Status column using percentile-based thresholds
N_thresh = df['Nitrogen'].quantile(0.75)
P_thresh = df['Phosphorus'].quantile(0.75)
K_thresh = df['Potassium'].quantile(0.75)

def get_status(row):
    high_count = 0
    if row['Nitrogen'] >= N_thresh:
        high_count += 1
    if row['Phosphorus'] >= P_thresh:
        high_count += 1
    if row['Potassium'] >= K_thresh:
        high_count += 1

    if high_count >= 2:
        return "Overuse"
    else:
        return "Optimal"

df['Status'] = df.apply(get_status, axis=1)

# Step 5: Encode categorical columns
le_soil = LabelEncoder()
le_crop = LabelEncoder()
le_fert = LabelEncoder()
le_status = LabelEncoder()

df['Soil_color'] = le_soil.fit_transform(df['Soil_color'])
df['Crop'] = le_crop.fit_transform(df['Crop'])
df['Fertilizer'] = le_fert.fit_transform(df['Fertilizer'])
df['Status'] = le_status.fit_transform(df['Status'])

# Step 6: Save preprocessed dataset
df.to_csv("dataset/final_dataset_preprocessed.csv", index=False)

# Step 7: Print info
print("Phase II Completed: Preprocessed dataset saved!")
print("Class distribution (Status):")
print(df['Status'].value_counts())
