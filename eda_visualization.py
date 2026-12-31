import pandas as pd
import matplotlib.pyplot as plt

# Load preprocessed dataset
df = pd.read_csv("dataset/final_dataset_preprocessed.csv")

print("Dataset Loaded Successfully!")
print(df.head())

# -----------------------------
# 1. Status Distribution
# -----------------------------
df['Status'].value_counts().plot(kind='bar')
plt.title("Distribution of Fertilizer Usage Status")
plt.xlabel("Status (0 = Optimal, 1 = Overuse)")
plt.ylabel("Count")
plt.show()

# -----------------------------
# 2. Nitrogen Distribution
# -----------------------------
df['Nitrogen'].hist(bins=30)
plt.title("Nitrogen Distribution")
plt.xlabel("Nitrogen")
plt.ylabel("Frequency")
plt.show()

# -----------------------------
# 3. Phosphorus Distribution
# -----------------------------
df['Phosphorus'].hist(bins=30)
plt.title("Phosphorus Distribution")
plt.xlabel("Phosphorus")
plt.ylabel("Frequency")
plt.show()

# -----------------------------
# 4. Potassium Distribution
# -----------------------------
df['Potassium'].hist(bins=30)
plt.title("Potassium Distribution")
plt.xlabel("Potassium")
plt.ylabel("Frequency")
plt.show()

# -----------------------------
# 5. pH vs Status
# -----------------------------
df.boxplot(column='pH', by='Status')
plt.title("pH vs Fertilizer Status")
plt.suptitle("")
plt.xlabel("Status")
plt.ylabel("pH")
plt.show()

# -----------------------------
# 6. Temperature vs Status
# -----------------------------
df.boxplot(column='Temperature', by='Status')
plt.title("Temperature vs Fertilizer Status")
plt.suptitle("")
plt.xlabel("Status")
plt.ylabel("Temperature")
plt.show()
