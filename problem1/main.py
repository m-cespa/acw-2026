from pathlib import Path


class Solution:
    def __init__(self, mode: str = "input"):
        self.p = Path(__file__).parent / f"{mode}.txt"

    @staticmethod
    def _get_compressed_dict(line: str) -> dict[str, int]:
        """
        dict = count(Xn compression)
        """
        d = {}
        last = (None, 0)

        for i, chara in enumerate(line):
            if last[0] is None:
                last = (chara, i)
                continue
            if chara != last[0]:
                block = f"{last[0]}{i - last[1]}"
                if block in d:
                    d[block] += 1
                else:
                    d[block] = 1
                last = (chara, i)

        block = f"{last[0]}{len(line) - last[1]}"
        if block in d:
            d[block] += 1
        else:
            d[block] = 1

        return d

    @staticmethod
    def _raw_cost(key: str, d: dict[str, int]) -> int:
        return len(key) * d[key]

    @staticmethod
    def _compressed_cost(key: str, d: dict[str, int]) -> int:
        return len(key) + d[key]

    def compress(self, line: str) -> int:
        line = line.strip()
        line_dict = self._get_compressed_dict(line)

        def compressed_cost(key: str) -> int:
            rc = self._raw_cost(key, line_dict)
            cc = self._compressed_cost(key, line_dict)
            diff = cc - rc
            return diff if diff < 0 else float("inf")

        # select top keys to compress
        sorted_keys = sorted(
            [(k, compressed_cost(k)) for k in line_dict], key=lambda x: x[1]
        )
        # take only top 26 of these keys if the cost difference is negative
        top_keys = [k for (k, cc) in sorted_keys if cc < 0][:26]
        bottom_keys = [k for k in line_dict if k not in top_keys]

        N = sum(self._raw_cost(key, line_dict) for key in line_dict)
        C = (
            sum(self._compressed_cost(key, line_dict) for key in top_keys)
            + 2
            + sum(self._raw_cost(key, line_dict) for key in bottom_keys)
        )
        return min(N, C)

    def solve(self) -> int:
        tot = 0

        with open(self.p, "r") as f:
            for i, line in enumerate(f):
                tot += (i + 1) * self.compress(line)

        return tot


if __name__ == "__main__":
    sol = Solution()
    print(sol.solve())
