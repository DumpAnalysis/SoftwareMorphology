# Software Morphology — companion materials

Dmitry Vostokov, December 2026
OpenTask — ISBN-13: 978-1-919135-19-9

**Repository:** https://github.com/DumpAnalysis/SoftwareMorphology

The reference print interior is the Version 6 print PDF
(164 pages, 4 x 6 inches), exported from the Word manuscript with LibreOffice
25.2.3.2 using lossless image compression, without resolution reduction.
The Word contents and subject index are static and reflect this PDF.
Repagination in another word processor requires rechecking their locators.
Inline mathematical expressions are editable text; complex display equations
retain their high-resolution renderings.


## Companion Investigations (Appendix D)

Repository: https://github.com/DumpAnalysis/SoftwareMorphology

Download the repository using Code > Download ZIP, or clone it:
  git clone https://github.com/DumpAnalysis/SoftwareMorphology.git
  cd SoftwareMorphology/labs

In labs/, run:
  python3 morph_lab.py all
The script uses the Python standard library. It regenerates the binary and
CSV fixtures and reproduces the worked examples and test output in expected.txt.
The final two lines are the exhaustive relational checks and seeded
uncertainty-bound checks. The extra examples preceding these lines check the
D1 graph dilations, D2 interval profile, Chapter 18 worked example,
Chapter 37 uncertainty and porosity examples, and three-valued hit-or-miss.
To check the output on Linux or WSL:
  python3 morph_lab.py all > actual.txt
  diff -u expected.txt actual.txt

Optional native capture of the memory-region fixture, on little-endian Linux/WSL:
  cc -g -O0 memory_capture.c -o capture
  ./capture
  od -Ax -tx4 -w16 fault.bin
Compare the capture and od output with capture.txt and od_fault.txt.
The three generated binary snapshots are byte-identical to the Python fixtures.
These are controlled teaching fixtures, not production crash dumps.
Read the procedures and limitations in Appendix D before interpreting them.


## Figures

The 17 figure PNGs and their generation script are included. To regenerate
these figures, install NumPy and Matplotlib in an appropriate Python environment
and run python3 draw.py from the package root. Font and plotting-library versions
can affect antialiasing. The provided PNGs are the figures used in the book.


## Publication notes

The companion materials are distributed through:
  https://github.com/DumpAnalysis/SoftwareMorphology

References [46]–[49]
are cited as related research materials without asserting publication dates
or venues. Reference [45] records the public page and Version 17 of
Residues in Diagnostics as reported in the independent review of
10 December 2026. No further source verification is asserted here.
The ISBN and copyright wording follow the author's instructions.


## License

The contents of this repository are licensed under the
PolyForm Strict License 1.0.0. The full text is in LICENSE, unchanged from
the text published by the PolyForm Project at
https://polyformproject.org/licenses/strict/1.0.0.
