import pandas as pd
import pickle
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Load dataset
data = pd.read_csv("dataset/final_dataset_preprocessed.csv")

X = data.drop("Status", axis=1)
y = data["Status"]

splits = [(0.2, "80-20"), (0.3, "70-30"), (0.4, "60-40")]

best_model = None
best_acc = 0

print("\n===== PHASE IV : MODEL EVALUATION =====\n")

for test_size, name in splits:
    print(f"\n--- Split {name} ---")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )

    rf = RandomForestClassifier(random_state=42)
    rf.fit(X_train, y_train)

    y_pred = rf.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    print("Accuracy:", acc)
    print(confusion_matrix(y_test, y_pred))
    print(classification_report(y_test, y_pred))

    if acc > best_acc:
        best_acc = acc
        best_model = rf

# ---------------- HYPERPARAMETER TUNING ---------------- #

print("\n===== HYPERPARAMETER TUNING =====")

params = {
    "n_estimators": [50, 100],
    "max_depth": [None, 5, 10],
    "min_samples_split": [2, 5],
    "min_samples_leaf": [1, 2]
}

grid = GridSearchCV(RandomForestClassifier(random_state=42),
                    params, cv=5, n_jobs=-1)

grid.fit(X_train, y_train)

print("Best Parameters:", grid.best_params_)

tuned_model = grid.best_estimator_

y_pred = tuned_model.predict(X_test)

print("\n===== FINAL TUNED MODEL =====")
print("Accuracy:", accuracy_score(y_test, y_pred))
print(confusion_matrix(y_test, y_pred))
print(classification_report(y_test, y_pred))

print("\n===== CROSS VALIDATION (Phase IV) =====")

rf_cv = RandomForestClassifier(n_estimators=50, random_state=42)

cv_scores = cross_val_score(rf_cv, X, y, cv=5)

print("Cross Validation Scores:", cv_scores)
print("Mean CV Accuracy:", cv_scores.mean())


# Save model
pickle.dump(tuned_model, open("model/fertilizer_model.pkl", "wb"))

print("\n✅ Final Model Saved Successfully")
