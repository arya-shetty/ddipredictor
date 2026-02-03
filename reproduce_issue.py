
import unittest
from unittest.mock import MagicMock, patch
import numpy as np
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.append("c:\\Users\\aruna\\AIMLdrug5")

from inference import HierarchicalSeverityPredictor, HierarchicalSeverityConfig

class TestInferenceLogic(unittest.TestCase):
    def setUp(self):
        # Mock models
        self.stage1_model = MagicMock()
        self.stage2_model = MagicMock()
        self.ordinal_encoder = MagicMock()
        
        # Configure mocks
        # Stage 1: Severe probability is 0.56
        # shape (1, 2) -> [[P(Non-Severe), P(Severe)]]
        # P(Severe) = 0.56
        self.stage1_model.predict_proba.return_value = np.array([[0.44, 0.56]])
        
        # Stage 2: 
        # Mild vs Moderate. 
        # Let's say it predicts Moderate strongly if it runs using logic.
        # classes_ = ["Mild", "Moderate"]
        self.stage2_model.classes_ = ["Mild", "Moderate"]
        # Predict probs for stage 2: Mild=0.2, Moderate=0.8
        self.stage2_model.predict_proba.return_value = np.array([[0.2, 0.8]])
        
        self.ordinal_encoder.transform.return_value = [[0, 0]]

    def test_severe_short_circuits(self):
        """
        Test that if P(Severe) >= Threshold, it returns Severe and DOES NOT run Stage 2.
        """
        # Config with threshold 0.5
        config = HierarchicalSeverityConfig(
            id1_col="ID1", id2_col="ID2",
            severe_threshold=0.5,  # 0.56 >= 0.5 -> Should be Severe
            stage1_hash_n_features=10,
            stage2_conf_threshold=0.6,
            stage2_fallback_class="Moderate"
        )
        
        predictor = HierarchicalSeverityPredictor(
            stage1_model=self.stage1_model,
            stage2_model=self.stage2_model,
            ordinal_encoder=self.ordinal_encoder,
            config=config
        )
        
        result = predictor.predict("drug1", "drug2")
        
        print("\n--- Test 1: Severe Short Circuit ---")
        print(f"P(Severe) input: 0.56")
        print(f"Threshold: 0.5")
        print(f"Result: {result}")
        
        # Assertions
        self.assertEqual(result['predicted_severity'], "Severe")
        self.assertAlmostEqual(result['confidence'], 0.56)
        # Verify Stage 2 was NOT called
        self.stage2_model.predict_proba.assert_not_called()

    def test_non_severe_runs_stage2(self):
        """
        Test that if P(Severe) < Threshold, it runs Stage 2.
        """
        # Config with threshold 0.6
        # 0.56 < 0.6 -> Should run Stage 2
        config = HierarchicalSeverityConfig(
            id1_col="ID1", id2_col="ID2",
            severe_threshold=0.6,
            stage1_hash_n_features=10,
            stage2_conf_threshold=0.6,
            stage2_fallback_class="Moderate"
        )
        
        predictor = HierarchicalSeverityPredictor(
            stage1_model=self.stage1_model, # Returns 0.56
            stage2_model=self.stage2_model,
            ordinal_encoder=self.ordinal_encoder,
            config=config
        )
        
        result = predictor.predict("drug1", "drug2")
        
        print("\n--- Test 2: Non-Severe runs Stage 2 ---")
        print(f"P(Severe) input: 0.56")
        print(f"Threshold: 0.6")
        print(f"Result: {result}")
        
        self.assertNotEqual(result['predicted_severity'], "Severe")
        # Verify Stage 2 WAS called
        self.stage2_model.predict_proba.assert_called()

if __name__ == '__main__':
    unittest.main()
