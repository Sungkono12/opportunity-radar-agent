from agent import Candidate, OpportunityRadarAgent, DEMO

def test_never_picks_paid_or_expired():
    pick = OpportunityRadarAgent().decide(DEMO)["pick"]
    assert pick not in ("Paid-entry contest", "Expired bounty")

def test_empty_when_nothing_qualifies():
    bad = [Candidate("paid", 100, 1, 1, 1, 5, fee_usd=10)]
    assert OpportunityRadarAgent().decide(bad)["pick"] is None

def test_many_slots_score_higher():
    a = Candidate("few", 3000, 3, 300, 5, 5)
    b = Candidate("many", 3000, 30, 300, 5, 5)
    assert b.score() > a.score()
