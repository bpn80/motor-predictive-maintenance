from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
n = 3000
normal = rng.normal(0, 1, n)
ax = 0.15 * normal + rng.normal(0, 0.03, n)
ay = 0.12 * normal + rng.normal(0, 0.03, n)
az = 9.81 + 0.18 * normal + rng.normal(0, 0.04, n)
current = 0.65 + rng.normal(0, 0.04, n)
df = pd.DataFrame({"ax": ax, "ay": ay, "az": az, "current_a": current})
out = Path(__file__).resolve().parents[1] / "dataset" / "mock_motor.csv"
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False)
print(f"Wrote {len(df)} synthetic samples to {out}")
