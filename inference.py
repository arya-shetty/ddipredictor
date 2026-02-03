from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import joblib
import numpy as np
from sklearn.feature_extraction import FeatureHasher


@dataclass(frozen=True)
class HierarchicalSeverityConfig:
    id1_col: str
    id2_col: str
    severe_threshold: float
    stage1_hash_n_features: int
    stage2_conf_threshold: float
    stage2_fallback_class: str


class HierarchicalSeverityPredictor:
    """Hierarchical severity predictor.

    Input: (ID1, ID2)
    Output:
      {
        "predicted_severity": "...",
        "probabilities": {"Mild": p, "Moderate": p, "Severe": p}
      }

    Notes:
    - Stage 1: binary Severe vs Non-Severe (probability thresholding)
    - Stage 2: Mild vs Moderate only if Stage-1 routes to Non-Severe, with confidence fallback
    - Unknown IDs are handled gracefully:
      - Stage 1 uses hashing (works for unseen strings)
      - Stage 2 uses OrdinalEncoder configured with unknown_value=-1
    """

    def __init__(
        self,
        stage1_model,
        stage2_model,
        ordinal_encoder,
        config: HierarchicalSeverityConfig,
    ) -> None:
        self.stage1_model = stage1_model
        self.stage2_model = stage2_model
        self.ordinal_encoder = ordinal_encoder
        self.config = config

        # FeatureHasher is stateless; created from frozen settings.
        self._hasher = FeatureHasher(
            n_features=self.config.stage1_hash_n_features,
            input_type="dict",
        )

    @staticmethod
    def load(artifact_dir: str | Path = "artifacts") -> "HierarchicalSeverityPredictor":
        artifact_dir = Path(artifact_dir)

        stage1_model = joblib.load(artifact_dir / "stage1_model.pkl")
        stage2_model = joblib.load(artifact_dir / "stage2_model.pkl")
        ordinal_encoder = joblib.load(artifact_dir / "ordinal_encoder.pkl")

        with open(artifact_dir / "hierarchical_config.json", "r", encoding="utf-8") as f:
            raw = json.load(f)

        cfg = HierarchicalSeverityConfig(
            id1_col=raw["id1_col"],
            id2_col=raw["id2_col"],
            severe_threshold=float(raw["stage1"]["calibration"]["severe_threshold"]),
            stage1_hash_n_features=int(raw["stage1"]["hasher"]["n_features"]),
            stage2_conf_threshold=float(raw["stage2"]["confidence_gate"]["threshold"]),
            stage2_fallback_class=str(raw["stage2"]["confidence_gate"]["fallback_class"]),
        )

        return HierarchicalSeverityPredictor(
            stage1_model=stage1_model,
            stage2_model=stage2_model,
            ordinal_encoder=ordinal_encoder,
            config=cfg,
        )

    def _stage1_features(self, id1: str, id2: str):
        # Deterministic hashing given identical strings.
        feat_dict = {f"ID1={id1}": 1, f"ID2={id2}": 1}
        return self._hasher.transform([feat_dict])

    def _stage2_features(self, id1: str, id2: str) -> np.ndarray:
        # OrdinalEncoder gracefully maps unknown IDs to -1 (as configured during training).
        return self.ordinal_encoder.transform([[str(id1), str(id2)]])

    def predict(self, id1: Optional[str], id2: Optional[str]) -> Dict:
        if id1 is None or id2 is None:
            raise ValueError("Both id1 and id2 must be provided (non-None).")

        id1 = str(id1)
        id2 = str(id2)

        # -------------------------------------------------------------
        # STAGE 1: Severe vs Non-Severe
        # -------------------------------------------------------------
        X1 = self._stage1_features(id1, id2)
        # Assuming binary: [0]=Non-Severe, [1]=Severe
        p_severe = float(self.stage1_model.predict_proba(X1)[:, 1][0])

        # RULE 1: If Severe condition met, return IMMEDIATELY.
        if p_severe >= self.config.severe_threshold:
            return {
                "predicted_severity": "Severe",
                "confidence": p_severe,
                "probabilities": {
                    "Mild": (1.0 - p_severe) * 0.5,
                    "Moderate": (1.0 - p_severe) * 0.5,
                    "Severe": p_severe
                }
            }

        # -------------------------------------------------------------
        # STAGE 2: Mild vs Moderate (ONLY runs if not Severe)
        # -------------------------------------------------------------
        X2 = self._stage2_features(id1, id2)
        p2 = self.stage2_model.predict_proba(X2)[0]
        classes = list(self.stage2_model.classes_)

        # robustly map probabilities
        p_mild_s2 = float(p2[classes.index("Mild")]) if "Mild" in classes else 0.0
        p_mod_s2 = float(p2[classes.index("Moderate")]) if "Moderate" in classes else 0.0
        
        # Confidence Gate Logic
        max_s2 = max(p_mild_s2, p_mod_s2)
        
        if max_s2 < self.config.stage2_conf_threshold:
            predicted = self.config.stage2_fallback_class
            # Confidence is the probability of the predicted class 
            # (or fallback class probability? User spec: "confidence = stage2_probs[1]" for Moderate)
            # We'll use the probability of the class we actually predicted.
            confidence = p_mod_s2 if predicted == "Moderate" else p_mild_s2
        else:
            predicted = "Mild" if p_mild_s2 > p_mod_s2 else "Moderate"
            confidence = max_s2

        # Combine probabilities
        p_nonsevere = 1.0 - p_severe
        s2_sum = p_mild_s2 + p_mod_s2
        if s2_sum > 0:
            final_mild = p_nonsevere * (p_mild_s2 / s2_sum)
            final_mod = p_nonsevere * (p_mod_s2 / s2_sum)
        else:
            final_mild = 0.0
            final_mod = p_nonsevere

        return {
            "predicted_severity": predicted,
            "confidence": float(confidence),
            "probabilities": {
                "Mild": final_mild,
                "Moderate": final_mod,
                "Severe": p_severe
            }
        }


# Convenience singleton-style API
_predictor: Optional[HierarchicalSeverityPredictor] = None


def predict_severity(id1: str, id2: str, artifact_dir: str | Path = "artifacts") -> Dict:
    """Load artifacts (cached) and return hierarchical severity prediction."""

    global _predictor
    if _predictor is None:
        _predictor = HierarchicalSeverityPredictor.load(artifact_dir)
    return _predictor.predict(id1, id2)
