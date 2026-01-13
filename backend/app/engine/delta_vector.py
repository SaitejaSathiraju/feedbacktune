class DeltaVector:
    def __init__(self):
        pass

    def calculate_distance(self, response: str, feedback_score: float) -> float:
        """
        Calculates the 'training signal' magnitude.
        If score is low, distance is high (needs big change).
        """
        # Placeholder logic
        if feedback_score is None:
            return 0.0
        return 1.0 - feedback_score
