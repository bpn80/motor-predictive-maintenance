from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split

root = Path(__file__).resolve().parents[1]
data = root / "dataset" / "motor_features.csv"
if not data.exists():
    raise SystemExit("Run generate_mock_data.py and make_features.py first.")
df = pd.read_csv(data)
X_train, X_test = train_test_split(df, test_size=0.2, random_state=42)
model = IsolationForest(n_estimators=150, contamination="auto", random_state=42)
model.fit(X_train)
scores = model.decision_function(X_test)
labels = model.predict(X_test)
print("SYNTHETIC DATA DEMONSTRATION — NOT FAULT DIAGNOSIS")
print(f"Evaluation windows: {len(X_test)}")
print(f"Flagged as anomalies by model: {(labels == -1).sum()}")
print(f"Mean decision score: {scores.mean():.5f}")
joblib.dump(model, root / "software" / "isolation_forest.joblib")
