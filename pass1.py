# Function to determine the size (in bytes) of an instruction based on its type and operand

def inst_size(inst, operand):
    # Format 1 instructions (1 byte)
    if inst in ["FIX", "FLOAT", "HIO", "NORM", "SIO", "TIO"]: 
        return 1
    # Format 2 instructions (2 bytes) - register-to-register operations (marked with 'r' suffix)
    elif inst.endswith('r'): 
        return 2 
    elif inst in ['CADD', 'CSUB', 'CLOAD', 'CSTORE']:
        return 4
    # RESW directive - reserves full words (3 bytes each)
    elif inst == "RESW":
        return 3 * int(operand)
    # RESB directive - reserves raw bytes
    elif inst == "RESB":
        return int(operand)
    # WORD directive - always 3 bytes
    elif inst == "WORD":
        return 3
    # BYTE directive - variable size depending on type
    elif inst == "BYTE":
        if operand.startswith("C"):  # Character constant - 1 byte per character
            return len(operand[2:-1])  # Length of string between quotes
        elif operand.startswith("X"):  # Hexadecimal constant - 1 byte per 2 hex digits
            return len(operand[2:-1]) // 2
    # Format 4 instructions (4 bytes) - extended format
    elif inst.startswith('+'): 
        return 4
    # Default case - Format 3 instructions (3 bytes)
    else:
        return 3


# Function to calculate and assign location counters to each instruction (Pass 1 of assembler)
def locationcounter(in_file, out_file):
    with open(in_file, 'r') as infile, open(out_file, 'w') as outfile:
        # Read and process the first line (should contain START directive)
        first_line = infile.readline().strip().split()

        # Verify START directive and get starting address
        if len(first_line) >= 3 and first_line[1] == "START":
            locctr = int(first_line[2], 16)  # Convert hex address to integer
        else:
            raise ValueError("There is no START")

        # Write first line with location counter
        locctrH = format(locctr, '04X')  # Format as 4-digit hex
        outfile.write(locctrH + ' ' + ' '.join(first_line) + '\n')

        # Process remaining lines
        for line in infile:
            line = line.strip()
            if line == "":  # Skip empty lines
                continue

            # Parse instruction components
            inst_arr = line.split()

            # Handle different instruction formats (with/without label/operand)
            if len(inst_arr) == 3:
                label, inst, operand = inst_arr
            elif len(inst_arr) == 2:
                inst, operand = inst_arr
            elif len(inst_arr) == 1:
                inst = inst_arr[0]
            else:
                continue  # Skip malformed lines

            # Handle BASE directive (doesn't consume space)
            if inst == "BASE":
                outfile.write(f"{locctr:04X} {' '.join(inst_arr)}\n")
                continue

            # Write current line with location counter
            locctrH = format(locctr, '04X')
            outfile.write(locctrH + ' ' + ' '.join(inst_arr) + '\n')

            # Calculate instruction size and update location counter
            instruction_size = inst_size(inst, operand)
            locctr += instruction_size


# Function to create a symbol table from intermediate code
def symboltable(in_file, out_file):
    with open(in_file, 'r') as infile, open(out_file, 'w') as outfile:
        for line in infile:
            line_arr = line.strip().split()

            # Only process lines with labels (4 elements: locctr, label, inst, operand)
            if len(line_arr) == 4:
                locctr = line_arr[0]
                label = line_arr[1]

                # Write label and address to symbol table if label exists
                if label != " ":  
                    outfile.write(label + ' ' + locctr + '\n')

def pass1():
    in_file = 'intermediate.txt'  
    out_file = 'out_pass1.txt'    
    locationcounter(in_file, out_file)
    symboltable(out_file, 'symbTable.txt')

if __name__ == "__main__":
    pass1()  