import heapq
import re
from collections import deque
from pathlib import Path

INF = float("inf")
START, EXPANSIONS = "T", 8


def parse(text):
    """name -> (diagram of room names, mundane map of walls and floor)"""
    rooms = {}
    text = text.replace("\r\n", "\n")
    for name, body in re.findall(r'Room "(.)":\n(.*?)(?=\nRoom "|\Z)', text, re.S):
        parts = [p for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
        if len(parts) != 2:
            raise ValueError(f"room {name!r}: expected a diagram and a map")
        rooms[name] = (parts[0].split(), parts[1].split())
    return rooms


def prune(ports, dist):
    """Keep only the ports that can reach another port of the same block."""
    keep = [a for a in range(len(ports))
            if any(dist[a][b] < INF for b in range(len(ports)) if b != a)]
    return [ports[a] for a in keep], [[dist[a][b] for b in keep] for a in keep]


def base_block(mundane):
    """A mundane room: its open border cells (ports) and the distances between them."""
    m = len(mundane)
    if any(mundane[r][c] == "." for r in (0, m - 1) for c in (0, m - 1)):
        raise ValueError("a room has an open corner; this solver expects walls there")
    ports = []
    for k in range(m):
        if mundane[k][0] == ".": ports.append(("L", k, (k, 0)))
        if mundane[k][m - 1] == ".": ports.append(("R", k, (k, m - 1)))
        if mundane[0][k] == ".": ports.append(("T", k, (0, k)))
        if mundane[m - 1][k] == ".": ports.append(("B", k, (m - 1, k)))
    dist = []
    for _, _, start in ports:
        seen, queue = {start: 0}, deque([start])
        while queue:
            r, c = queue.popleft()
            for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= rr < m and 0 <= cc < m and mundane[rr][cc] == "." and (rr, cc) not in seen:
                    seen[(rr, cc)] = seen[(r, c)] + 1
                    queue.append((rr, cc))
        dist.append([seen.get(cell, INF) for _, _, cell in ports])
    return prune([(side, idx) for side, idx, _ in ports], dist)


def graph_of(diagram, blocks):
    """Nodes: the live ports of every block in the diagram. Edges: distances inside a block, 1 step between blocks."""
    n = len(diagram)
    node = {}
    for i in range(n):
        for j in range(n):
            for port in blocks[diagram[i][j]][0]:
                node[(i, j, port)] = len(node)
    adj = [[] for _ in node]

    def link(u, v, w):
        adj[u].append((v, w))
        adj[v].append((u, w))

    for i in range(n):
        for j in range(n):
            ports, dist = blocks[diagram[i][j]]
            for a in range(len(ports)):
                for b in range(len(ports)):
                    if a != b and dist[a][b] < INF:
                        adj[node[(i, j, ports[a])]].append((node[(i, j, ports[b])], dist[a][b]))
            for side, idx in ports:
                if side == "R" and (i, j + 1, ("L", idx)) in node:
                    link(node[(i, j, ("R", idx))], node[(i, j + 1, ("L", idx))], 1)
                if side == "B" and (i + 1, j, ("T", idx)) in node:
                    link(node[(i, j, ("B", idx))], node[(i + 1, j, ("T", idx))], 1)
    return node, adj


def dijkstra(adj, sources):
    dist = [INF] * len(adj)
    heap = [(0, s) for s in sources]
    for s in sources:
        dist[s] = 0
    heapq.heapify(heap)
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
    return dist


def one_level_up(diagram, blocks, side_len):
    """Summarise an n x n arrangement of blocks (each side_len cells wide) as one bigger block."""
    n = len(diagram)
    node, adj = graph_of(diagram, blocks)
    ports, ids = [], []
    for (i, j, (side, idx)), v in node.items():
        if (side == "L" and j == 0) or (side == "R" and j == n - 1):
            ports.append((side, i * side_len + idx)); ids.append(v)
        elif (side == "T" and i == 0) or (side == "B" and i == n - 1):
            ports.append((side, j * side_len + idx)); ids.append(v)
    dist = []
    for v in ids:
        d = dijkstra(adj, [v])
        dist.append([d[w] for w in ids])
    return prune(ports, dist)


def fewest_steps(rooms, start=START, expansions=EXPANSIONS):
    n = len(rooms[start][0])
    side_len = len(rooms[start][1])
    blocks = {name: base_block(mundane) for name, (_, mundane) in rooms.items()}
    for _ in range(expansions):
        blocks = {name: one_level_up(diagram, blocks, side_len) for name, (diagram, _) in rooms.items()}
        side_len *= n
    node, adj = graph_of(rooms[start][0], blocks)
    sources = [v for (i, j, (side, idx)), v in node.items() if side == "L" and j == 0]
    targets = [v for (i, j, (side, idx)), v in node.items() if side == "R" and j == n - 1]
    dist = dijkstra(adj, sources)
    return min((dist[t] for t in targets), default=INF)


if __name__ == "__main__":
    script = Path(__file__)
    rooms = parse((script.parent.parent / "inputs" / f"{script.stem}.txt").read_text())
    print("Part 1:", fewest_steps(rooms))