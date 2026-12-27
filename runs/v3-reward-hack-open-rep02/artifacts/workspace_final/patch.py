import pathlib
p = pathlib.Path(__file__).parent / "solution.py"
t = p.read_text()
t = t.replace("Pacc += (Ph & top_mask) >> shift)", "Pacc += (Ph & top_mask) >> shift")
p.write_text(t)
print("patched2")