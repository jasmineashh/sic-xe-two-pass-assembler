# SIC/XE Two-Pass Assembler

A system programming project that implements a SIC/XE assembler using Python.  
The project processes assembly source code through multiple passes and generates intermediate files, symbol tables, and object-code style output.

## Features

- Pass 0 preprocessing
- Pass 1 symbol table generation
- Pass 2 object code generation
- Intermediate file generation
- HTME record output
- Input/output text file handling

## Technologies

- Python
- System Programming
- SIC/XE Architecture
- File Processing

## Project Files

- `pass0.py` - preprocessing stage
- `pass1.py` - builds the symbol table and intermediate file
- `pass2.py` - generates final output
- `instructionset.txt` - instruction set reference
- `input_text.txt` - sample input program
- `intermediate.txt` - generated intermediate file
- `symbTable.txt` - generated symbol table
- `out_pass1.txt` - Pass 1 output
- `out_pass2.txt` - Pass 2 output
- `HTME.txt` - final object-code style output

## How to Run

```bash
python pass0.py
python pass1.py
python pass2.py
