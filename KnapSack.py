import itertools
import tracemalloc
import time


def bruteforce_knapsack(weight, value, capacity, no_of_items):
    best_value = 0
    best_set = []
    for i in range(no_of_items + 1):
        for j in itertools.combinations(range(no_of_items), i):
            total_weight = sum(weight[k] for k in j)
            total_value = sum(value[k] for k in j)
            if total_weight <= capacity and total_value > best_value:
                best_value = total_value
                best_set = j
    return best_value, list(best_set)


def iterative_dp_knapsack(weight, value, capacity, no_of_items):
    dp = [[0] * (capacity + 1) for _ in range(no_of_items + 1)]

    for i in range(1, no_of_items + 1):
        weight_i = weight[i - 1]
        value_i = value[i - 1]
        for j in range(1, capacity + 1):
            if weight_i <= j:
                dp[i][j] = max(dp[i - 1][j], dp[i - 1][j - weight_i] + value_i)
            else:
                dp[i][j] = dp[i - 1][j]

    max_value = dp[no_of_items][capacity]
    selected = []
    j = capacity

    for i in range(no_of_items, 0, -1):
        if dp[i][j] != dp[i - 1][j]:
            selected.append(i - 1)
            j -= weight[i - 1]

    selected.reverse()
    return max_value, selected


def recursive_dp_knapsack(weight, value, capacity, no_of_items):
    dp = {}
    best = knapsack_recursive(0, capacity, weight, value, no_of_items, dp)
    chosen = []
    i = 0
    remaining = capacity

    while i < no_of_items and remaining > 0:
        knapsack_recursive(i + 1, remaining, weight, value, no_of_items, dp)
        take = -1

        if weight[i] <= remaining:
            take = value[i] + knapsack_recursive(i + 1, remaining - weight[i],
                                                 weight, value, no_of_items, dp)

        if take >= 0 and take == dp.get((i, remaining), -1):
            chosen.append(i)
            remaining -= weight[i]

        i += 1

    return best, chosen


def knapsack_recursive(i, remaining, weight, value, no_of_items, dp):
    if i == no_of_items or remaining == 0:
        return 0
    if (i, remaining) in dp:
        return dp[i, remaining]
    best = knapsack_recursive(i + 1, remaining, weight, value, no_of_items, dp)
    if weight[i] <= remaining:
        best = max(best, value[i] + knapsack_recursive(i + 1, remaining - weight[i],
                                                       weight, value, no_of_items, dp))
    dp[i, remaining] = best
    return best


def comparison():
    sizes = [5, 10, 20]  # different item counts
    capacity = int(input("Enter knapsack capacity: "))

    for n in sizes:
        print(f"\n--- Enter data for {n} items ---")
        weight = []
        value = []
        for i in range(n):
            w = int(input(f"Weight of item {i + 1}: "))
            v = int(input(f"Value of item {i + 1}: "))
            weight.append(w)
            value.append(v)

        # Brute Force
        tracemalloc.start()
        start = time.time()
        bf_value, bf_items = bruteforce_knapsack(weight, value, capacity, n)
        bf_time = time.time() - start
        bf_mem = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        print(f"Brute Force: Value={bf_value}, Items={bf_items}, Time={bf_time:.6f}s, Memory={bf_mem} bytes")

        # Iterative DP
        tracemalloc.start()
        start = time.time()
        dp_value, dp_items = iterative_dp_knapsack(weight, value, capacity, n)
        dp_time = time.time() - start
        dp_mem = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        print(f"Iterative DP: Value={dp_value}, Items={dp_items}, Time={dp_time:.6f}s, Memory={dp_mem} bytes")

        # Recursive DP
        tracemalloc.start()
        start = time.time()
        rec_value, rec_items = recursive_dp_knapsack(weight, value, capacity, n)
        rec_time = time.time() - start
        rec_mem = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        print(f"Recursive DP: Value={rec_value}, Items={rec_items}, Time={rec_time:.6f}s, Memory={rec_mem} bytes")


if __name__ == "__main__":
    comparison()
