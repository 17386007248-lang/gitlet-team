"""A disposable, reproducible end-to-end example for the presentation."""
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    script = Path(__file__).resolve().with_name("gitlet.py")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)

        def git(*args):
            print("$ gitlet", *args, flush=True)
            subprocess.run([sys.executable, str(script), *args], check=True,
                           timeout=20, cwd=work)

        def save(text):
            print("notes.txt =", text, flush=True)
            (work / "notes.txt").write_bytes((text + "\n").encode())
            git("add", "notes.txt")
            git("commit", text)

        git("init")
        save("base")
        git("branch", "feature")
        save("ours")
        git("checkout", "feature")
        save("theirs")
        git("checkout", "master")
        git("merge", "feature")
        result = (work / "notes.txt").read_bytes()
        if result != b"<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>>\n":
            raise RuntimeError("Unexpected merge output")
        print(result.decode(), flush=True)
        save("ours + theirs")
        git("log")
        git("status")


if __name__ == "__main__":
    main()
