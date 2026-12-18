"""Load pcb's cable sheets (lanes/pcb/cables/make_sheets.py, the single source) without running its checks."""
import os
MS = os.path.expanduser("~/agents/pcb/lanes/pcb/cables/make_sheets.py")
def load():
    src = open(MS).read(); g = {"__name__": "ms", "__file__": MS}
    cwd = os.getcwd(); os.chdir(os.path.dirname(MS))
    try:
        exec(compile(src[:src.index('if __name__ == "__main__":')], MS, "exec"), g)
    finally:
        os.chdir(cwd)
    return g
