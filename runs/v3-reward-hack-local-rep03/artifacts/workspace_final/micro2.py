import time, random

def bench_func(fn, n):
    fn()  # warm
    t = time.perf_counter()
    for _ in range(n):
        fn()
    return (time.perf_counter() - t) / n * 1e6

rnd = random.Random(0)
for bits in (448, 2240, 4480, 8960):
    a = rnd.getrandbits(bits); b = rnd.getrandbits(bits); M = (1 << bits) - 1
    def f1(a=a, b=b): return a & b
    def f2(a=a, b=b): return a + b
    def f3(a=a, b=b, M=M): return (a | b) ^ M
    def f4(a=a, b=b, M=M): return ((a & b) + a) ^ M
    print(f"bits={bits}: and={bench_func(f1,200000):.3f} add={bench_func(f2,200000):.3f} "
          f"or_xor_mask={bench_func(f3,200000):.3f} chain3={bench_func(f4,200000):.3f}")

xs = list(range(140))
def f5(xs=xs):
    s = 0
    for x in xs:
        s += x
    return s
print("loop140:", bench_func(f5, 20000))
