from collections import Counter
from pathlib import Path


class Solution:
    def __init__(self, mode: str = "input"):
        needles = []

        p = Path(__file__).parent / f"{mode}.txt"
        with p.open() as f:
            for i, line in enumerate(f):
                if i == 0:
                    self.haystack = line.strip().split(" ")
                else:
                    needles.append(line.strip())

        self.count = Counter(needles)
        for k, v in self.count.items():
            self.count[k] = {"freq": v, "seen": False}
        self.trie = self.construct_trie(needles)

    @staticmethod
    def construct_trie(arr: list[str]) -> dict:
        """
        Takes an array of strings and construct a trie
        E.g.
            arr = ['ca', 'cat', 'cot']
            trie = {'c': {'a': {'#': None, 't': {'#': None}}, 'o': {'t': {'#': None}}}}
        """
        trie = {}
        pointer = trie
        for word in arr:
            pointer = trie
            for chara in word:
                pointer.setdefault(chara, {})
                pointer = pointer[chara]
            if "#" not in pointer:
                pointer["#"] = None

        return trie

    def solve(self) -> int:
        tot = 0
        pointers = []

        for i in range(len(self.haystack)):
            for chara in self.haystack[i]:
                # add new trie pointers
                to_add = []
                if chara in self.trie:
                    to_add.append((self.trie[chara], chara, i))

                # prune and advance pointers
                pointers = [
                    (p[chara], word + chara, idx)
                    for (p, word, idx) in pointers
                    if chara in p
                ]
                pointers += to_add

                # check for completions
                for p, word, idx in pointers:
                    if "#" in p and not self.count[word]["seen"]:
                        tot += self.count[word]["freq"] * idx
                        self.count[word]["seen"] = True

        # add -1 for all unseen
        for k in self.count:
            if not self.count[k]["seen"]:
                tot -= 1

        return tot


if __name__ == "__main__":
    sol = Solution(mode="input")
    print(sol.solve())
