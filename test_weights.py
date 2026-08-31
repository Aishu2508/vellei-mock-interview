from app.services.interview_engine import WEIGHTS
def test_weights(): assert round(sum(WEIGHTS.values()),2)==1.0
