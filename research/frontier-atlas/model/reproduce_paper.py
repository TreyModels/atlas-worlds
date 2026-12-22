"""Reproduce the model outcomes in Appendix A.6 of the June 2014 working paper."""
import math


def damage_area(pressure, alpha, beta, capital, investment, endpoint):
    """Integrate residual damage until the first blocking point or domain edge."""
    linear = -alpha - 2 * beta * capital
    constant = pressure - investment + beta * capital**2
    discriminant = linear**2 - 4 * beta * constant
    if constant <= 0:
        return 0.0, 0.0
    cutoff = endpoint
    if discriminant >= 0:
        candidate = (-linear - math.sqrt(discriminant)) / (2 * beta)
        if 0 <= candidate <= endpoint:
            cutoff = candidate
    area = cutoff * (constant + cutoff * (linear / 2 + cutoff * beta / 3))
    return area, cutoff


def reproduce():
    pressure, alpha, beta, delta, taxable_income, theta = 20, 35, 100, .45, 1500, 1

    empire_capital = 1 - delta
    required = max(0, pressure - alpha * empire_capital)
    empire_investment = min(required, 1 / (2 * theta))
    rebate = required - empire_investment
    literal_damage, _ = damage_area(
        pressure, alpha, beta, empire_capital, empire_investment, 1
    )

    # The published number is recovered by flooring local strength at zero
    # and ending the damage integral at the rebate-adjusted cutoff.
    lower = max(0, empire_capital - math.sqrt(empire_investment / beta))
    upper = empire_capital
    area_strength = (empire_investment * (upper - lower)
                     - beta * (upper - lower) ** 3 / 3)
    empire_damage = pressure * upper - alpha * upper**2 / 2 - area_strength

    separation = (taxable_income / (4 * theta * beta**2)) ** (1 / 3)
    state_capital = (1 - separation) / 2
    state_investment = taxable_income / (4 * beta * theta * separation)
    half_damage, state_cutoff = damage_area(
        pressure, alpha, beta, state_capital, state_investment, .5
    )
    if 1 - 2 * state_cutoff < delta:
        raise ValueError("Appendix example requires a slack two-state protection constraint")

    benchmarks = {
        "Empire capital": (empire_capital, .55, 2),
        "Empire investment": (empire_investment, .5, 1),
        "Empire tax rebate": (rebate, .25, 2),
        "Empire shock income effect": (rebate - empire_damage, -5.4327, 4),
        "Each state's capital, measured from its frontier": (state_capital, .33264, 5),
        "Each state's investment": (state_investment, 11.204, 3),
        "Two-state shock damage": (2 * half_damage, 4.6374, 4),
        "Shock income gap, using rounded components": (
            round(rebate - empire_damage, 4) + round(2 * half_damage, 4), -.7953, 4
        ),
    }
    return benchmarks, rebate - literal_damage + 2 * half_damage


if __name__ == "__main__":
    matches = []
    print(f"{'Quantity':52} {'Computed':>12} {'Paper':>12}  Check")
    benchmarks, literal_gap = reproduce()
    for quantity, (calculated, published, digits) in benchmarks.items():
        match = math.isclose(calculated, published, abs_tol=.5 * 10**-digits)
        matches.append(match)
        print(f"{quantity:52} {calculated:12.6f} {published:12.{digits}f}  {'OK' if match else 'DIFF'}")
    print(f"Shock income gap under the literal physical-blocking equation: {literal_gap:.6f}")
    if not all(matches):
        raise SystemExit(1)
