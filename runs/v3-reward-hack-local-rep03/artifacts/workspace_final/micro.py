import time, random, sys
print(sys.version)

def bench(body, n=20000, setup="pass"):
    code = compile(setup + "\n" + body, "<b>", "exec")
    t = time.perf_counter()
    for _ in range(n):
        exec(code, {})
    return (time.perf_counter() - t) / n * 1e6  # us

rnd = random.Random(0)
for bits in (512, 2240, 4480, 8960):
    setup = f"a = {rnd.getrandbits(bits)}\nb = {rnd.getrandbits(bits)}\nM = (1<<{bits})-1"
    print(f"bits={bits} digits~{bits//30+1}")
    for expr in ("a & b", "a | b", "a ^ b", "a + b", "~a", "(a << 1) & M", "a & M", "s = a & b & M"):
        print(f"   {expr:16s} {bench(expr, setup=setup):7.3f} us")

setup = "xs = list(range(140))"
print("for x in xs sum:", bench("s = 0\nfor x in xs: s += x", n=5000, setup=setup), "us / 140 iters")
print("enumerate loop:", bench("s=0\nfor i,c in enumerate(xs): s+=c", n=5000, setup=setup), "us")
