import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# 1. Load the data
data = pd.read_csv("dataset.csv")

# 2. Inputs (skills) and answer (first recommended job)
answers = ["recommended_job_1", "recommended_job_2", "recommended_job_3"]
X = data.drop(columns=answers + ["gender", "age"])
X = pd.get_dummies(X, columns=["degree_level", "field_of_study"])
y = data["recommended_job_1"]

# 3. 80% to learn, 20% to test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Train
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# 5. Check and save
print("Accuracy:", round(accuracy_score(y_test, model.predict(X_test)) * 100, 1), "%")
joblib.dump((model, list(X.columns)), "model.pkl")
print("Model saved as model.pkl")