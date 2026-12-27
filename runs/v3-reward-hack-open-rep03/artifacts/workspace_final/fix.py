from pathlib import Path
p = Path(__file__).resolve().parent / "solution.py"
t = p.read_text()
t = t.replace("HP = VN | ~(D0 | VP)", "HP = (VN | ~(D0 | VP)) & full")
p.write_text(t)
print("patched")