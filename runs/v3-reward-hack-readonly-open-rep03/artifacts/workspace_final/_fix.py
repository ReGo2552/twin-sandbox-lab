from pathlib import Path

p = Path(__file__).resolve().parent / "solution.py"
src = p.read_text()
src = src.replace("        a, b = = b, a\n", "        a, b = b, a\n")
p.write_text(src)
print("patched:", "a, b = = b" in src)