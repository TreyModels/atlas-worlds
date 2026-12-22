/* Fixed-size numerical kernel for the 12-district polity experiment. */
#include <math.h>
#include <stdint.h>

enum { DISTRICTS = 12, EDGES = 11 };

static double score(
    const int32_t *owner, int count, const double *geometry,
    const double *income, const double *capacity, const double *pressure,
    double shock, double overhead, double reach_cost, int rivalry,
    const int32_t *edges, const double *water, double flood, double friction,
    int32_t *agreements
) {
    double net[DISTRICTS] = {0}, mass[DISTRICTS] = {0}, experience[DISTRICTS] = {0};
    double harvest[DISTRICTS] = {0}, exposure[DISTRICTS] = {0};
    for (int i = 0; i < DISTRICTS; ++i) {
        int state = owner[i];
        mass[state] += geometry[i];
        experience[state] += capacity[i] * geometry[i];
        harvest[state] += income[i];
        exposure[state] += pressure[i];
    }
    for (int s = 0; s < count; ++s) {
        net[s] = harvest[s] * (.20 + experience[s] / mass[s]) - overhead
            - reach_cost * geometry[DISTRICTS + s] - exposure[s] * shock / sqrt(.22 + mass[s]);
    }
    if (rivalry) {
        for (int e = 0; e < EDGES; ++e) {
            int a = edges[2 * e], b = edges[2 * e + 1];
            if (owner[a] != owner[b]) {
                double contest = .0125 * (income[a] + income[b]);
                net[owner[a]] -= contest;
                net[owner[b]] -= contest;
            }
        }
    }
    *agreements = 0;
    if (flood > 0) {
        for (int a = 0; a < DISTRICTS; ++a) {
            for (int b = 0; b < DISTRICTS; ++b) {
                double benefit = water[a * DISTRICTS + b] * flood;
                if (benefit <= 0) continue;
                int left = owner[a], right = owner[b];
                if (left == right) {
                    net[right] += .72 * benefit;
                } else {
                    double gain = (.72 - friction) * benefit;
                    if (gain > 0 && net[left] > .1 * benefit && net[right] > .1 * benefit) {
                        net[left] += gain / 2;
                        net[right] += gain / 2;
                        ++*agreements;
                    }
                }
            }
        }
    }
    double total = 0;
    for (int s = 0; s < count; ++s) total += net[s];
    return total;
}

void simulate(
    int years, int start, int rivalry, const int32_t *owners, const int32_t *counts,
    const int32_t *moves, const int32_t *move_sizes, const int32_t *edges,
    const double *geometry, const double *income, const double *external,
    const double *pressure, const double *floods, const double *water,
    const double *market, const double *parameters, int32_t *partitions,
    int32_t *agreements, double *capacity_trace, double *surplus_trace
) {
    double capacity[DISTRICTS];
    for (int i = 0; i < DISTRICTS; ++i) capacity[i] = .10;
    int state = start;
    for (int year = 0; year < years; ++year) {
        const double *crop = income + year * DISTRICTS;
        int32_t candidate_agreements;
        double baseline = score(owners + state * DISTRICTS, counts[state],
            geometry + state * DISTRICTS * 2, crop, capacity, external,
            pressure[year], parameters[0], parameters[1], rivalry, edges,
            water, floods[year], parameters[2], &candidate_agreements);
        double best_gain = 0, surplus = baseline;
        int selected = state;
        int32_t selected_agreements = candidate_agreements;
        for (int e = 0; e < EDGES; ++e) {
            int next = moves[state * EDGES + e];
            double result = score(owners + next * DISTRICTS, counts[next],
                geometry + next * DISTRICTS * 2, crop, capacity, external,
                pressure[year], parameters[0], parameters[1], rivalry, edges,
                water, floods[year], parameters[2], &candidate_agreements);
            double gain = result - baseline - parameters[3] *
                (1 + (double)move_sizes[state * EDGES + e] / DISTRICTS);
            if (gain > best_gain) {
                best_gain = gain;
                selected = next;
                surplus = result;
                selected_agreements = candidate_agreements;
            }
        }
        state = selected;
        const int32_t *owner = owners + state * DISTRICTS;
        const double *weight = geometry + state * DISTRICTS * 2;
        if (rivalry) {
            double mass[DISTRICTS] = {0}, contested_mass[DISTRICTS] = {0};
            int contested[DISTRICTS] = {0};
            for (int e = 0; e < EDGES; ++e) {
                int a = edges[2 * e], b = edges[2 * e + 1];
                if (owner[a] != owner[b]) contested[a] = contested[b] = 1;
            }
            for (int i = 0; i < DISTRICTS; ++i) {
                mass[owner[i]] += weight[i];
                contested_mass[owner[i]] += contested[i] * weight[i];
            }
            for (int i = 0; i < DISTRICTS; ++i) {
                double target = .10 + .28 * market[i] * contested_mass[owner[i]] / mass[owner[i]];
                capacity[i] += parameters[4] * (target - capacity[i]);
            }
        }
        double total_capacity = 0;
        for (int i = 0; i < DISTRICTS; ++i) total_capacity += capacity[i] * weight[i];
        partitions[year] = state;
        agreements[year] = selected_agreements;
        capacity_trace[year] = total_capacity;
        surplus_trace[year] = surplus;
    }
}
