"""Check the paper's no-threat equilibrium against Appendix A.1's border rule."""
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Game:
    income: float
    beta: float
    theta: float

    def border(self, left_seat, right_seat, left_spend, right_spend):
        gap = right_seat - left_seat
        if gap <= 0:
            raise ValueError("This check requires distinct ordered seats")
        change = left_spend - right_spend
        if change > self.beta * gap**2:
            return 1.0
        if change < -self.beta * gap**2:
            return 0.0
        return (left_seat + right_seat) / 2 + change / (2 * self.beta * gap)

    def payoff(self, left_seat, right_seat, left_spend, right_spend):
        return self.income * self.border(left_seat, right_seat, left_spend, right_spend) - (
            self.theta * left_spend**2
        )

    def audit(self, distance):
        left, right = (1 - distance) / 2, (1 + distance) / 2
        distance = right - left
        spend = self.income / (4 * self.beta * self.theta * distance)
        payoff = self.payoff(left, right, spend, spend)
        collapse_threshold = spend + self.beta * distance**2
        # The takeover inequality in Appendix A.1 is strict. Use a small
        # explicit increment and record its realized payoff as well as the limit.
        deviation = collapse_threshold + max(1e-9, collapse_threshold * 1e-8)
        deviation_border = self.border(left, right, deviation, spend)
        gain = self.payoff(left, right, deviation, spend) - payoff
        gain_limit = self.income - self.theta * collapse_threshold**2 - payoff
        step = min(spend, self.beta * distance**2) * .01
        assert payoff > self.payoff(left, right, spend + step, spend)
        assert payoff > self.payoff(left, right, spend - step, spend)
        assert deviation_border == 1.0
        assert self.border(left, right, spend, deviation) == 0.0
        return dict(distance=distance, left_seat=left, right_seat=right, equilibrium_spending=spend,
                    equilibrium_payoff=payoff, deviation_spending=deviation,
                    deviation_payoff=payoff + gain, deviation_gain=gain, gain_limit=gain_limit,
                    profitable_deviation=gain > 0)


def run():
    paper = Game(1500, 100, 1)
    distance = (paper.income / (4 * paper.theta * paper.beta**2)) ** (1 / 3)
    example = paper.audit(distance)
    assert abs(example["left_seat"] - .332642) < 1e-6
    assert abs(example["equilibrium_spending"] - 11.203512) < 1e-6
    assert abs(example["gain_limit"] / paper.income - (.5 - .75 * distance)) < 1e-10
    print("Appendix A.6 parameters, no-threat continuation")
    for key, value in example.items():
        print(f"{key:24s} {value:.8f}" if isinstance(value, float) else f"{key:24s} {value}")

    rows = []
    for i in range(5, 100):
        distance = i / 100
        game = Game(4 * distance**3, 1, 1)
        result = game.audit(distance)
        expected = game.income * (.5 - .75 * distance)
        assert abs(result["gain_limit"] - expected) < 1e-10
        assert result["profitable_deviation"] == (distance < 2 / 3)
        rows.append(result)

    path = Path(__file__).resolve().parent / "grid-results" / "equilibrium-audit.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified local optimality and the collapse-deviation threshold in {len(rows)} cases")


if __name__ == "__main__":
    run()
