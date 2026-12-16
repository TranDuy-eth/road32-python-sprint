import os
from itertools import chain, islice

try:
    from _heapq import heappop, heappush
except ImportError:
    from heapq import heappop, heappush


INF = 1 << 60
NODE_BITS = 13
NODE_MASK = (1 << NODE_BITS) - 1


def integer_chunks(data):
    # Split at newlines so no integer spans two chunks.
    start = 0
    while (newline := data.find(b"\n", start + 65_536)) != -1:
        end = newline + 1
        yield map(int, data[start:end].split())
        start = end
    yield map(int, data[start:].split())


def solve(data):
    numbers = chain.from_iterable(integer_chunks(data))
    read = numbers.__next__
    pop, push = heappop, heappush
    node_bits, node_mask = NODE_BITS, NODE_MASK
    output = []

    for _ in range(read()):
        n, m, s = read(), read(), read()
        if m == 0 or s == n:
            remaining = s + 3 * m
            next(islice(numbers, remaining - 1, remaining))
            output.append(f"{s} 0")
            continue

        distances = [INF] * n
        queue = sorted(islice(numbers, s))
        for hub in queue:
            distances[hub] = hub

        # Roads and queue entries store the destination in the low bits.
        adjacency = [[] for _ in range(n)]
        roads = islice(numbers, 3 * m)
        for u, v, weight in zip(roads, roads, roads):
            adjacency[u].append((weight << node_bits) | v)

        reachable = total = 0
        while queue:
            entry = pop(queue)
            u = entry & node_mask
            if entry != distances[u]:
                continue
            reachable += 1
            base = entry - u
            total += base
            if reachable == n:
                break
            for road in adjacency[u]:
                v = road & node_mask
                candidate = base + road
                if candidate < distances[v]:
                    distances[v] = candidate
                    push(queue, candidate)

        output.append(f"{reachable} {total >> node_bits}")

    return "\n".join(output) + "\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    filename = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, filename), "rb") as input_file:
        output = solve(input_file.read())
    with open(os.path.join(output_dir, filename[:-3] + ".out"), "wb") as output_file:
        output_file.write(output.encode("utf-8"))


if __name__ == "__main__":
    main()
