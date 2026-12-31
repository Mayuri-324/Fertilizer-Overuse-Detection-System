import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

df = pd.read_csv("dataset/final_dataset_preprocessed.csv")

le_soil = LabelEncoder()
le_crop = LabelEncoder()

df['Soil_color'] = le_soil.fit_transform(df['Soil_color'])
df['Crop'] = le_crop.fit_transform(df['Crop'])

X = df.drop('Status', axis=1)
y = df['Status']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print(f"Logistic Regression Accuracy Percentage: {accuracy * 100:.2f}%")
print(classification_report(y_test, y_pred))
