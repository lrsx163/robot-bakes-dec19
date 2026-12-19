"""A tiny flour-dusted kitchen robot proudly presents a lopsided sourdough.

The artwork (entry.png, 1024x1024) was drawn deterministically with
Pillow during the build session: the loaf is wider than the robot,
rears up in a huge bubble on the left, and droops like a tired
pancake on the right -- while the baker beams as if it were a trophy.

This entry point uses only the standard library, so it runs in any
Python 3 environment: it copies the bundled entry.png next to this
file to /output/entry.png byte for byte.
"""
import os


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "rb") as f:
        data = f.read()
    os.makedirs("/output", exist_ok=True)
    out = "/output/entry.png"
    with open(out, "wb") as f:
        f.write(data)
    try:
        os.chmod(out, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
