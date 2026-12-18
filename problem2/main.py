from pathlib import Path


class Solution:
    def __init__(self, mode: str = "input"):
        self.p = Path(__file__).parent / f"{mode}.txt"
        self.graph = self.construct_graph()

    def construct_graph(self) -> dict[str, set[str]]:
        graph = {}

        with open(self.p, "r") as f:
            for line in f:
                nodeA, nodeB = line.strip().split(" -- ")
                if nodeA not in graph:
                    graph[nodeA] = {nodeB}
                else:
                    graph[nodeA].add(nodeB)
                if nodeB not in graph:
                    graph[nodeB] = {nodeA}
                else:
                    graph[nodeB].add(nodeA)

        return graph

    @staticmethod
    def longest_path(graph: dict[str, set[str]]) -> int:
        """
        Longest path in acyclic unweighted graph
        """
        # define integer mapping for nodes to bitmask visited
        _map = {k: i for i, k in enumerate(graph)}

        def _parse(a: int, b: str | None, default: str) -> tuple[int, str]:
            return (1 + a, b if b is not None else default)

        visited = 0

        def _dfs(node: str) -> tuple[int, str | None]:
            nonlocal visited

            if visited & (1 << _map[node]):
                return -1, None
            visited |= 1 << _map[node]  # visit node
            distances = [_parse(*_dfs(neighbour), node) for neighbour in graph[node]]
            visited &= ~(1 << _map[node])  # unvisit node

            return max(distances, key=lambda x: x[0])

        nodeA = next(iter(_map.keys()))
        _, nodeB = _dfs(nodeA)
        return _dfs(nodeB)[0]

    def solve(self) -> int:
        return self.longest_path(self.graph)


if __name__ == "__main__":
    sol = Solution(mode="input")
    print(sol.solve())
