from models.entities import Session, Placement
from algorithms.dfs_backtracking import is_valid_placement

s1 = Session("S1", "C1", "theory", "T1", 2, ["G2"])
s2 = Session("S2", "C2", "lab", "T2", 2, ["G2"])

p1 = Placement("S1", "sun", "8:30", "R1")
p2 = Placement("S2", "sun", "9:30", "R2")

placements = {
    "S1": p1
}

sessions = [s1, s2]

result = is_valid_placement(
    s2,
    p2,
    placements,
    sessions
)

print(result)