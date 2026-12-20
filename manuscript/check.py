from collections import Counter
from itertools import product


def partitions(size, pairs):
    for labels in product(range(-pairs, pairs + 1), repeat=size):
        largest = 0
        for label in labels:
            if abs(label) > largest:
                if label != largest + 1:
                    break
                largest = label
        else:
            if largest != pairs:
                continue
            blocks = [{0}] + [set() for _ in range(2 * pairs)]
            for magnitude, label in enumerate(labels, start=1):
                if not label:
                    blocks[0].update((-magnitude, magnitude))
                else:
                    even = 2 * abs(label)
                    blocks[even].add(magnitude if label > 0 else -magnitude)
                    blocks[even - 1].add(-magnitude if label > 0 else magnitude)
            yield blocks


def complement(blocks, size):
    return [{(size + 1 - value if value > 0 else -size - 1 - value)
             if value else 0 for value in block} for block in blocks]


def minimum(block):
    return min(map(abs, block))


def standardize(blocks):
    pairs = [blocks[index:index + 2] for index in range(1, len(blocks), 2)]
    pairs.sort(key=lambda pair: minimum(pair[0]))
    return blocks[:1] + [block for left, right in pairs for block in
                         ((right, left) if minimum(left) in left else (left, right))]


def counted(blocks, test):
    return {(value, target_index) for target_index, target in enumerate(blocks)
            for earlier in blocks[:target_index] for value in earlier
            if test(value, target)}


def ros(blocks):
    return counted(blocks, lambda value, target: value >= minimum(target))


def rcb(blocks):
    return counted(blocks, lambda value, target: 0 < value <= max(map(abs, target)))


def decode(size, maxima, digits):
    from collections import deque
    live = []
    pending = deque()
    unopened = len(maxima)
    pairs = []
    zero = {0}
    for x in range(1, size + 1):
        final = x in maxima
        if final:
            d = pending.popleft() if live else None
        else:
            d = next(digits)
        if d is None or d < 2 * unopened:
            assert unopened > 0
            unopened -= 1
            pairs.append([{-x}, {x}])
            if d is not None:
                pending.append(d)
            if not final:
                live.append(pairs[-1])
        else:
            r, odd = divmod(d - 2 * unopened, 2)
            if r == len(live):
                assert not final and not odd
                zero.update([x, -x])
            else:
                pair = live[-1-r]
                pair[1-odd].add(x)
                pair[odd].add(-x)
                if final:
                    live.pop(-1-r)
        assert len(pending) == len(live)
    assert not (live or pending or unopened)
    return [zero] + [b for pair in pairs for b in pair]


def key(blocks):
    return tuple(map(frozenset, blocks))


def ordered_test():
    from itertools import combinations, permutations
    total = 0
    for n in range(6):
        for k in range(n+1):
            actual, predicted = Counter(), Counter()
            for pi in partitions(n,k):
                pairs = [pi[i:i+2] for i in range(1,2*k,2)]
                O = tuple(minimum(pair[0]) for pair in pairs)
                for order in permutations(range(k)):
                    for signs in product([1,-1],repeat=k):
                        blocks = [pi[0]] + [b for i in order for b in pairs[i][::signs[i]]]
                        lob = sum(0 < x <= minimum(b) for i,B in enumerate(blocks)
                                  for b in blocks[:i] for x in B)
                        actual[O,order,lob] += 1
                        total += 1
            for O in combinations(range(1,n+1),k):
                for order in permutations(range(k)):
                    poly = Counter({0:1})
                    for x in range(1,n+1):
                        if x in O:
                            i = O.index(x)
                            base = 2*sum(j>i for j in order[:order.index(i)])
                            terms = [base, base+1]
                        else:
                            terms = [0]
                            for pos,i in enumerate(order):
                                if O[i]<x:
                                    terms.extend([2*sum(O[j]>x for j in order[:pos])]*2)
                        q = Counter()
                        for e,v in poly.items():
                            for a in terms:
                                q[e+a] += v
                        poly = q
                    for e,v in poly.items():
                        predicted[O,order,e] = v
            assert actual == predicted
    print(f'{total} ordered partitions through n=5. All left-opener products agree.')


def main():
    from itertools import combinations
    witness = [{0}, {-1, 2, 3}, {1, -2, -3}]
    image = standardize(complement(witness, 3))
    assert image == [{0}, {-1, -2, 3}, {1, 2, -3}]
    assert ros(witness) == {(2, 2), (3, 2)} and rcb(image) == {(3, 2)}
    print('Witness gives ros = 2 and rcb after standardization = 1.')
    total = 0
    for n in range(7):
        for k in range(n+1):
            shift = k*(k-1)
            direct = set()
            opener, closer = Counter(), Counter()
            failures = 0
            for pi in partitions(n, k):
                direct.add(key(pi))
                w = len(ros(pi))
                z = tuple(sorted(x for x in pi[0] if x > 0))
                C = tuple(sorted(max(map(abs,b)) for b in pi[2::2]))
                O = tuple(sorted(n+1-minimum(b) for b in pi[2::2]))
                opener[O, w, tuple(sorted(n+1-x for x in z))] += 1
                closer[C, len(rcb(pi))-shift, z] += 1
                diff = len(rcb(standardize(complement(pi,n))))-w-shift
                failures += (diff != 0)
                if k == 1:
                    p = sum(x>0 for x in pi[1])
                    swap = max(map(abs,pi[1])) in pi[1]
                    assert diff == (len(pi[1])-2*p if swap else 0)
            assert opener == closer
            assert (failures == 0) == (k in (0,n) or (n,k)==(2,1))
            if n < 3:
                assert failures == 0
            for C in combinations(range(1,n+1),k):
                ranges = [range(2*sum(c>x for c in C)+1)
                          for x in range(1,n+1) if x not in C]
                for digits in product(*ranges):
                    pi = decode(n,C,iter(digits))
                    direct.remove(key(pi))
                    assert tuple(sorted(max(map(abs,b)) for b in pi[2::2])) == C
                    assert len(rcb(pi)) == sum(digits)+shift
                    nonmax = [x for x in range(1,n+1) if x not in C]
                    assert {x for x in pi[0] if x > 0} == {
                        x for x,d,r in zip(nonmax,digits,ranges) if d == r.stop-1}
            assert not direct
            count = sum(closer.values())
            total += count
            print(f'n={n} k={k} partitions={count} pointwise_failures={failures}')
    print(f'{total} partitions. All fixed-maximum, weight, zero-set and bijection checks passed.')


if __name__ == '__main__':
    main()
    ordered_test()

