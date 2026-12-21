# Q-learning on a 4 x 4 gridworld, checked against value iteration. Only NumPy is needed.
#
#   S . . .      S = start (cell 0), G = goal (+1, cell 15)
#   . H . H      H = hole (-1, episode ends)
#   . . . H      every other move costs -0.04
#   H . . G
import numpy as np

N = 4
HOLES = {5, 7, 11, 12}
GOAL = 15
MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]          # up, right, down, left
ARROWS = "↑→↓←"
gamma = 0.9


def step(s, a):
    """Move from cell s with action a. Returns (next cell, reward, episode finished?)."""
    r, c = divmod(s, N)
    dr, dc = MOVES[a]
    r2, c2 = min(max(r + dr, 0), N - 1), min(max(c + dc, 0), N - 1)   # walls keep you in the grid
    s2 = r2 * N + c2
    if s2 == GOAL:
        return s2, 1.0, True
    if s2 in HOLES:
        return s2, -1.0, True
    return s2, -0.04, False


# ---- Value iteration: knows the rules (the model), sweeps every state
V = np.zeros(N * N)
for sweep in range(1, 100):
    V_new = V.copy()
    for s in range(N * N):
        if s in HOLES or s == GOAL:
            continue
        options = []
        for a in range(4):
            s2, r, done = step(s, a)
            options.append(r + (0 if done else gamma * V[s2]))
        V_new[s] = max(options)
    change = np.abs(V_new - V).max()
    V = V_new
    if change < 1e-6:
        break
print(f"value iteration converged in {sweep} sweeps")

# ---- Q-learning: does not know the rules, learns from trial and error
rng = np.random.default_rng(0)
Q = np.zeros((N * N, 4))
alpha, eps = 0.1, 1.0
returns = []
for episode in range(5000):
    s, done, total = 0, False, 0.0
    while not done:
        if rng.random() < eps:
            a = int(rng.integers(4))                 # explore
        else:
            a = int(np.argmax(Q[s]))                 # exploit
        s2, r, done = step(s, a)
        target = r if done else r + gamma * Q[s2].max()
        Q[s, a] += alpha * (target - Q[s, a])        # the Q-learning update
        s, total = s2, total + r
    eps = max(0.05, eps * 0.999)
    returns.append(total)

print("average return, first 500 episodes:", round(float(np.mean(returns[:500])), 3))
print("average return, last 500 episodes :", round(float(np.mean(returns[-500:])), 3))

for r in range(N):
    row = []
    for c in range(N):
        s = r * N + c
        if s in HOLES:
            row.append("  H  ")
        elif s == GOAL:
            row.append("  G  ")
        else:
            row.append(f"{ARROWS[int(np.argmax(Q[s]))]} {V[s]:.2f}")
    print("  ".join(row))

# Greedy route from the start
s, route = 0, [0]
while s not in HOLES and s != GOAL and len(route) < 20:
    s, _, _ = step(s, int(np.argmax(Q[s])))
    route.append(s)
print("route:", route)
np.save("gridworld_Q.npy", Q)
np.save("gridworld_V.npy", V)
np.save("gridworld_returns.npy", np.array(returns))
