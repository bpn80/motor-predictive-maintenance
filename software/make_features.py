from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
source = root / "dataset" / "mock_motor.csv"
if not source.exists():
    raise SystemExit("Run generate_mock_data.py first.")
df = pd.read_csv(source)
mag = np.sqrt(df.ax**2 + df.ay**2 + df.az**2)
rows = []
window = 50
for start in range(0, len(df) - window + 1, window):
    seg = mag.iloc[start:start + window].to_numpy()
    cur = df.current_a.iloc[start:start + window].to_numpy()
    rows.append({
        "accel_rms": float(np.sqrt(np.mean(seg**2))),
        "accel_std": float(np.std(seg)),
        "accel_peak_to_peak": float(np.ptp(seg)),
        "current_mean": float(np.mean(cur)),
        "current_std": float(np.std(cur))
    })
out = root / "dataset" / "motor_features.csv"
pd.DataFrame(rows).to_csv(out, index=False)
print(f"Wrote {len(rows)} feature windows to {out}")
