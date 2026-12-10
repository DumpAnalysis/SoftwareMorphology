# Software Morphology — companion materials

Dmitry Vostokov, December 2026  
OpenTask — ISBN-13: 978-1-919135-19-9

These materials accompany Appendix D of *Software Morphology*, Version 6
(164 pages, 4 × 6 inches).

## Companion investigations (Appendix D)

Download the repository using **Code > Download ZIP**, or clone it:

```sh
git clone https://github.com/DumpAnalysis/SoftwareMorphology.git
cd SoftwareMorphology/labs
```

In `labs/`, run:

```sh
python3 morph_lab.py all
```

The script uses the Python standard library. It regenerates the binary and CSV
fixtures and reproduces the worked examples and test output in `expected.txt`.
The final two lines are the exhaustive relational checks and seeded
uncertainty-bound checks. The extra examples preceding these lines check the
D1 graph dilations, D2 interval profile, Chapter 18 worked example,
Chapter 37 uncertainty and porosity examples, and three-valued hit-or-miss.

To check the output on Linux or WSL:

```sh
python3 morph_lab.py all > actual.txt
diff -u expected.txt actual.txt
```

Optional native capture of the memory-region fixture, on little-endian Linux/WSL:

```sh
cc -g -O0 memory_capture.c -o capture
./capture
od -Ax -tx4 -w16 fault.bin
```

Compare the capture and od output with `capture.txt` and `od_fault.txt`.
The three generated binary snapshots are byte-identical to the Python fixtures.
These are controlled teaching fixtures, not production crash dumps.
Read the procedures and limitations in Appendix D before interpreting them.

## Figures

The 17 figure PNGs and their generation script are included. To regenerate
these figures, install NumPy and Matplotlib in an appropriate Python environment
and run the following command from the repository root:

```sh
python3 draw.py
```

Font and plotting-library versions can affect antialiasing. The provided PNGs
are the figures used in the book.

## License

The contents of this repository are licensed under the
PolyForm Strict License 1.0.0. See [LICENSE](LICENSE), unchanged from
the text published by the [PolyForm Project](https://polyformproject.org/licenses/strict/1.0.0).
