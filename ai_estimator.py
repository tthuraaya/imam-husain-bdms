"""
AI Prediction Module
---------------------
Implements the "AI Features" section of the proposal:
  - Estimate waiting time using historical event data.
  - Predict donor processing time.
  - Continuously update waiting estimates as the queue changes.

Approach
~~~~~~~~
For each checkpoint (Registration, Medical Screening, Blood Donation,
Recovery Zone) we train a small linear-regression model on real
historical service times pulled from the Attendance table:

    duration_minutes ~ donors_ahead_at_arrival + hour_of_day

`donors_ahead_at_arrival` captures congestion (busier checkpoint -> longer
service time due to shared doctor/volunteer attention), and `hour_of_day`
captures daily patterns (e.g. rush right after Dhuhr prayer, slow periods
early morning). When there isn't enough historical data yet for a
checkpoint (cold start, e.g. a brand-new campaign), we fall back to
sensible default durations so the system still produces a usable estimate
from minute one, and simply gets smarter as real data accumulates.

The model is intentionally lightweight (scikit-learn LinearRegression) so
it can be retrained in a few milliseconds every time an estimate is
requested -- this is what "continuously update waiting estimates as the
queue changes" means in practice here: the model is always trained on the
freshest data available.
"""
from typing import Dict, List
import numpy as np
from sklearn.linear_model import LinearRegression

STAGE_ORDER = ["Registration", "Medical Screening", "Blood Donation", "Recovery Zone"]

# Cold-start defaults (minutes) used until enough real samples exist per checkpoint.
DEFAULT_DURATIONS = {
    "Registration": 5,
    "Medical Screening": 12,
    "Blood Donation": 10,
    "Recovery Zone": 15,
}

MIN_SAMPLES_TO_TRAIN = 6


class WaitTimeAI:
    """A tiny, self-retraining regression ensemble: one model per checkpoint."""

    def __init__(self):
        self.models: Dict[str, LinearRegression] = {}
        self.sample_counts: Dict[str, int] = {}
        self.trained = False

    def train(self, conn):
        """Refit one linear model per checkpoint using completed Attendance rows."""
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT
                    a.Checkpoint,
                    EXTRACT(EPOCH FROM (a.TimeOut - a.TimeIn)) / 60.0 AS duration_minutes,
                    EXTRACT(HOUR FROM a.TimeIn) AS hour_of_day,
                    (
                        SELECT COUNT(*) FROM Attendance a2
                        WHERE a2.Checkpoint = a.Checkpoint
                          AND a2.EventID = a.EventID
                          AND a2.TimeIn < a.TimeIn
                          AND (a2.TimeOut IS NULL OR a2.TimeOut > a.TimeIn)
                    ) AS donors_ahead
                FROM Attendance a
                WHERE a.TimeOut IS NOT NULL
                  AND a.TimeOut > a.TimeIn
                ORDER BY a.TimeIn DESC
                LIMIT 500;
            """)
            rows = cursor.fetchall()
        finally:
            cursor.close()

        by_checkpoint: Dict[str, List[tuple]] = {stage: [] for stage in STAGE_ORDER}
        for checkpoint, duration, hour, donors_ahead in rows:
            if checkpoint in by_checkpoint and duration is not None and 0 < duration < 180:
                by_checkpoint[checkpoint].append((float(donors_ahead or 0), float(hour or 0), float(duration)))

        self.models = {}
        self.sample_counts = {}
        for stage, samples in by_checkpoint.items():
            self.sample_counts[stage] = len(samples)
            if len(samples) >= MIN_SAMPLES_TO_TRAIN:
                X = np.array([[s[0], s[1]] for s in samples])
                y = np.array([s[2] for s in samples])
                model = LinearRegression()
                model.fit(X, y)
                self.models[stage] = model

        self.trained = True

    def predict_stage_duration(self, checkpoint: str, donors_ahead: int, hour_of_day: int) -> float:
        model = self.models.get(checkpoint)
        if model is not None:
            predicted = float(model.predict([[donors_ahead, hour_of_day]])[0])
            # Guard against nonsensical extrapolation (negative or absurdly high minutes)
            floor = DEFAULT_DURATIONS[checkpoint] * 0.4
            ceiling = DEFAULT_DURATIONS[checkpoint] * 4 + donors_ahead * 5
            return round(min(max(predicted, floor), ceiling), 1)
        # Cold start fallback: default duration, nudged up by real-time congestion
        return round(DEFAULT_DURATIONS[checkpoint] + donors_ahead * (DEFAULT_DURATIONS[checkpoint] * 0.4), 1)

    def predict_total_wait(self, current_checkpoint: str, donors_ahead: int, hour_of_day: int) -> dict:
        """Predicts remaining wait time (minutes) from the donor's current checkpoint
        through the end of the process, plus a stage-by-stage breakdown."""
        if current_checkpoint not in STAGE_ORDER:
            return {"total_minutes": 0, "breakdown": [], "model_confidence": "n/a"}

        idx = STAGE_ORDER.index(current_checkpoint)
        breakdown = []

        current_duration = self.predict_stage_duration(current_checkpoint, donors_ahead, hour_of_day)
        breakdown.append({"checkpoint": current_checkpoint, "minutes": current_duration, "donors_ahead": donors_ahead})
        total = current_duration

        for stage in STAGE_ORDER[idx + 1:]:
            duration = self.predict_stage_duration(stage, 0, hour_of_day)
            breakdown.append({"checkpoint": stage, "minutes": duration, "donors_ahead": 0})
            total += duration

        samples_used = self.sample_counts.get(current_checkpoint, 0)
        if samples_used >= MIN_SAMPLES_TO_TRAIN:
            confidence = "high" if samples_used >= 25 else "medium"
        else:
            confidence = "low (learning)"

        return {
            "total_minutes": round(total),
            "breakdown": breakdown,
            "model_confidence": confidence,
            "samples_used": samples_used,
        }


# Single shared instance used by the API layer.
wait_time_ai = WaitTimeAI()
