"""build_ideas.py PACK.json OUT.html : puts the pack drawing (pack_lines.py) into ideas.src.html"""
import pathlib, sys
s = (pathlib.Path(__file__).parent / "ideas.src.html").read_text(); assert s.count("/*PACK*/") == 1
pathlib.Path(sys.argv[2]).write_text(s.replace("/*PACK*/", pathlib.Path(sys.argv[1]).read_text()))
