"""Opportunity Radar Agent.

An agent that scores free, no-capital competitions and explains its pick.
The reasoning core is deterministic and offline; an OpenMinion/Cortensor
adapter interface is provided so the same agent can call a hosted model
for summarisation when credentials are available. No key is required to
run the demo, and no paid entry is ever recommended.
"""
import json
from dataclasses import dataclass

@dataclass
class Candidate:
    name: str; pool_usd: float; slots: int; entrants: int
    hours: float; days_left: float; fee_usd: float = 0.0
    def score(self):
        if self.fee_usd > 0 or self.days_left <= 0: return 0.0
        urgency = 1.5 if self.days_left <= 2 else 1.0
        # risk-adjusted: more slots = lower variance, certainty factor slots/(slots+5)
        return (self.pool_usd / max(1, self.slots)) * min(1, self.slots / max(1, self.entrants)) / max(.5, self.hours) * urgency * (self.slots/(self.slots+5))

class ModelAdapter:
    """Interface for OpenMinion SDK / Cortensor inference.
    Implement complete(prompt) with the SDK client when access is granted;
    the default returns None and the agent falls back to templated text."""
    def complete(self, prompt): return None

class OpportunityRadarAgent:
    def __init__(self, model=None): self.model = model or ModelAdapter()
    def decide(self, candidates):
        ranked = sorted(candidates, key=lambda c: c.score(), reverse=True)
        ranked = [c for c in ranked if c.score() > 0]
        if not ranked:
            return {"pick": None, "reason": "No free, live candidate passed the filters."}
        top = ranked[0]
        reason = (f"{top.name}: ${top.pool_usd:,.0f} across {top.slots} slots, "
                  f"~{top.entrants} entrants, {top.hours}h of work, "
                  f"{top.days_left} days left, zero entry fee.")
        summary = self.model.complete(f"Summarise this pick in one line: {reason}")
        return {"pick": top.name, "score": round(top.score(), 2),
                "reason": summary or reason,
                "ranking": [{"name": c.name, "score": round(c.score(), 2)} for c in ranked]}

DEMO = [
    Candidate("Gift Game Jam (itch.io)", 2000, 3, 120, 4, 1),
    Candidate("Presage DEV Challenge", 3000, 10, 60, 8, 9),
    Candidate("Jingle to New Year Jam", 300, 6, 40, 3, 10),
    Candidate("Paid-entry contest", 50000, 5, 500, 20, 5, fee_usd=50),
    Candidate("Expired bounty", 5000, 10, 30, 2, -1),
]

if __name__ == "__main__":
    print(json.dumps(OpportunityRadarAgent().decide(DEMO), indent=2))
