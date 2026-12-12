from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Policy:
    minimum_gain: int = 2
    changed_minimum: int = 1
    useful_cost: int = 1
    critical: tuple = ("instruction", "clarification")

    def assess(self, base, candidate):
        lost = [k for k, ok in base["skills"].items() if ok and not candidate["skills"][k]]
        gain = candidate["done"] - base["done"]
        net = gain - self.useful_cost * len(set(lost) - {"incidental"})
        return dict(gain=gain, lost=lost, net=net,
                    eligible=net >= self.minimum_gain and candidate["changed"] >= self.changed_minimum
                    and not set(lost).intersection(self.critical))
