# ─────────────────────────────────────────────
# model.py — Defect Severity Predictor
# ─────────────────────────────────────────────

import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# ── STEP 1: Load the dataset ──────────────────
# pd.read_csv reads our CSV file into a table (called a DataFrame)
# Think of it like loading an Excel sheet into memory
df = pd.read_csv("data/test_cases.csv")

print("=== Dataset Loaded ===")
print(df)           # prints the full table
print()

# ── STEP 2: Separate Features from Labels ─────
# Features = the INPUT columns the model uses to make decisions
# Labels   = the OUTPUT column (what we want to predict)

features = df[["priority", "affected_users", "is_crash"]]  # X — inputs
labels   = df["severity"]                                   # y — expected output

# ── STEP 3: Split data into Training and Testing sets ─
# We train on 80% of the data, test on the remaining 20%
# This is like: use 80% of test cases to teach the model,
# then check if it passes the remaining 20%

X_train, X_test, y_train, y_test = train_test_split(
    features, labels,
    test_size=0.2,      # 20% held back for testing
    random_state=42     # fixed seed so results are reproducible
)

# ── STEP 4: Train the Model ───────────────────
# DecisionTreeClassifier = a model that learns a set of IF/ELSE rules
# .fit() = teaches the model using our training data
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

print("=== Model Trained Successfully ===")
print()

# ── STEP 5: Evaluate Model Accuracy ──────────
# Make predictions on the test set
y_predicted = model.predict(X_test)

# Compare predictions vs actual labels
accuracy = accuracy_score(y_test, y_predicted)
print(f"=== Model Accuracy: {accuracy * 100:.1f}% ===")
print()

# ── STEP 6: Expose a prediction function ──────
# This function is what your test cases will call
def predict_severity(priority, affected_users, is_crash):
    """
    Predicts bug severity based on 3 inputs.

    Parameters:
        priority (int)        : 1=Low, 2=Medium, 3=High
        affected_users (int)  : number of users impacted
        is_crash (int)        : 1 if app crashes, 0 if not

    Returns:
        str: "High" or "Low"
    """
    input_data = [[priority, affected_users, is_crash]]
    prediction = model.predict(input_data)
    return prediction[0]   # returns "High" or "Low"
