import base64
from enum import Enum
from pathlib import Path


class ObjectType(Enum):
    String = 0
    Integer = 1
    Boolean = 2
    Nil = 3
    Map = 4
    Array = 5


class Solution:
    def __init__(self, mode: str = "input"):
        p = Path(__file__).parent / f"{mode}.txt"

        with open(p, "r") as f:
            t = f.read().strip()
            t = t.encode("ascii")
            raw_bytes = base64.decodebytes(t)

        magic_bytes, rest = raw_bytes.split(b"\n", 1)
        assert magic_bytes.hex(" ") == "c5 c7 57"
        N, rest = rest.split(b"\n", 1)
        N = int(N.decode("ascii"))

        self.offsets = []
        for _ in range(N):
            line, rest = rest.split(b"\n", 1)
            self.offsets.append(int(line.decode("ascii")))

        self.data = raw_bytes
        self.n = len(raw_bytes)

    @staticmethod
    def parse_string(data: bytes, pos: int, n: int) -> tuple[str, int]:
        p = pos + 1  # skip opening double quote
        chars = []

        while p < n:
            if data[p : p + 1] == b'"':
                break
            if data[p : p + 1] == b"\\":
                p += 1
            chars.append(data[p : p + 1].decode("ascii"))
            p += 1

        return "".join(chars), p + 1  # close the string

    @staticmethod
    def parse_int(data: bytes, pos: int, n: int) -> tuple[int, int]:
        p = pos

        if p < n and data[p : p + 1] in {b"+", b"-"}:
            p += 1

        while p < n and data[p : p + 1].isdigit():
            p += 1

        return int(data[pos:p].decode("ascii")), p

    def parse_map(self, data: bytes, pos: int, n: int) -> tuple[dict, int]:
        p = pos + 1  # skip opening brace
        results = {}

        while p < n:
            p = self.skip(data, p, self.n)  # skip any whitespace before key
            if data[p : p + 1] == b"}":
                break
            key, p = self.parse_string(data, p, self.n)  # parse the string key
            p = self.skip(data, p, self.n)  # skip any whitespace after key before "=>"
            p += 2  # skip the "=>"

            value = self.parse_value(
                data, p
            )  # parse the value, skipping whitespace before
            p = value[2]
            results[key] = value

        return results, p + 1

    def parse_array(self, data: bytes, pos: int, n: int) -> tuple[list, int]:
        p = pos + 1  # skip opening bracket
        arr = []

        while p < n:
            p = self.skip(data, p, self.n)  # skip any whitespace before object
            if data[p : p + 1] == b"]":
                break

            obj = self.parse_value(data, p)
            p = obj[2]
            arr.append(obj)

            p = self.skip(data, p, self.n)  # skip any whitespace after object
            if data[p : p + 1] == b";":
                p += 1  # skip the ";" separator

        return arr, p + 1

    @staticmethod
    def skip(data: bytes, pos: int, n: int) -> int:
        while pos < n and data[pos : pos + 1] in {b"\n", b" "}:
            pos += 1
        return pos

    def parse_value(self, data: bytes, pos: int) -> tuple[ObjectType, ...]:
        pos = self.skip(data, pos, self.n)
        ch = data[pos : pos + 1]

        if ch == b'"':
            return ObjectType.String, *self.parse_string(data, pos, self.n)
        if ch == b"{":
            return ObjectType.Map, *self.parse_map(data, pos, self.n)
        if ch == b"[":
            return ObjectType.Array, *self.parse_array(data, pos, self.n)
        if data.startswith(b"true", pos):
            return ObjectType.Boolean, True, pos + 4
        if data.startswith(b"false", pos):
            return ObjectType.Boolean, False, pos + 5
        if data.startswith(b"nil", pos):
            return ObjectType.Nil, None, pos + 3
        if ch in {b"+", b"-"} or ch.isdigit():
            return ObjectType.Integer, *self.parse_int(data, pos, self.n)

    def fingerprint(self, object: tuple[ObjectType, ...]) -> int:
        object_type, data, _ = object
        match object_type:
            case ObjectType.String:
                return len(data)
            case ObjectType.Integer:
                return abs(data)
            case ObjectType.Boolean:
                return int(data)
            case ObjectType.Nil:
                return 31
            case ObjectType.Map:
                return sum(len(k) * self.fingerprint(v) for k, v in data.items()) + 3
            case ObjectType.Array:
                return sum(self.fingerprint(o) for o in data) + 1

    def solve(self) -> int:
        tot = 0

        for i, pos in enumerate(self.offsets):
            tot += i * self.fingerprint(self.parse_value(self.data, pos))

        return tot


if __name__ == "__main__":
    sol = Solution(mode="input")
    print(sol.solve())
