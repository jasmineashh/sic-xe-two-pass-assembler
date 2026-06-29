def instructionset():
    full_inst = {}  # Dictionary to store instruction set
    with open('instructionset.txt', 'r') as file:
        for line in file:
            line_arr = line.strip().split()  # Split line into components
            if len(line_arr) == 2:  # Only process valid instruction lines
                mnemonic, opcode = line_arr
                full_inst[mnemonic] = opcode  # Add to instruction dictionary
    return full_inst


def symbtable():
    symbTable = {}  # Dictionary to store symbol table
    with open('symbTable.txt', 'r') as symbfile:
        for line in symbfile:
            label, addr = line.strip().split()  # Split line into label and address
            symbTable[label] = int(addr, 16)  # Convert address to integer and store
    return symbTable

registers = {'A': 0, 'X': 1, 'L': 2, 'B': 3, 'S': 4, 'T': 5, 'F1': 6, 'F2': 7, 'PC': 8, 'SW': 9}


#   n = 1 for indirect addressing, 0 for immediate
#   i = 1 for simple addressing, 0 for indirect
def N_I(operand):
    if operand.startswith('#'):  # Immediate addressing
        return 0, 1
    elif operand.startswith('@'):  # Indirect addressing
        return 1, 0
    else:  # Simple addressing
        return 1, 1

# Returns 1 if ",X" is in operand (indexed addressing), 0 otherwise
def X(operand):
    return 1 if ",X" in operand else 0

# Function to generate Format 1 object code
def format1(opcode, inst):
    objcode = int(inst[opcode], 16)  # Get opcode value from instruction set
    return f"{objcode:02X}"  # Format as 2-digit hex

# Function to generate Format 2 object code for register operations
def format2(opcode, operand, inst):
    regs = operand.split(',')  # Split operand into registers
    r1 = registers.get(regs[0], 0)  # Get first register code
    r2 = registers.get(regs[1], 0) if len(regs) > 1 else 0  # Get second register code if exists
    objcode = int(inst[opcode], 16)  # Get base opcode
    return f"{objcode:02X}{r1:X}{r2:X}"  # Format as opcode + register codes

# Function to generate Format 3 (3-byte) object code
def format3(opcode, operand, inst, symtab, pc, base_addr):
    n, i = N_I(operand)  # Get addressing mode bits
    x = X(operand)  # Get indexed addressing bit
    e = 0  # Format 3 has e=0
    
    # Handle immediate numeric values 
    if n == 0 and i == 1 and operand[1:].isdigit():
        disp = int(operand[1:])  # Use the literal value as displacement
        b, p = 0, 0  # No base or PC relative for immediate values
    else:
        # Process symbolic operands
        label = operand.replace("#", "").replace("@", "").replace(",X", "")
        ta = symtab.get(label, 0)  # Get target address from symbol table
        
        # Calculate displacement (PC-relative or base-relative)
        disp = ta - pc
        if -2048 <= disp <= 2047:  # Check if PC-relative fits in 12 bits
            p, b = 1, 0  # PC-relative
            if disp < 0:  # Handle negative displacement
                disp &= 0xFFF  # Convert to 12-bit two's complement
        else:
            p, b = 0, 1  # Base-relative
            disp = ta - base_addr  # Calculate displacement from base

    # Construct object code
    op = int(inst[opcode], 16)  # Get base opcode
    ni = (n << 1) | i  # Combine n and i bits
    x_bit = x << 3  # Position x bit
    b_bit = b << 2  # Position b bit
    p_bit = p << 1  # Position p bit
    e_bit = e  # Position e bit

    objcode = (op & 0xFC) | ni  # Combine opcode with ni bits
    flags = x_bit | b_bit | p_bit | e_bit  # Combine flag bits

    return f"{objcode:02X}{flags:X}{disp:03X}"  # Format as 6-digit hex

# Function to generate Format 4 (4-byte) object code for extended instructions
def format4(opcode, operand, inst, symtab):
    op = opcode[1:]  # Remove '+' from opcode
    n, i = N_I(operand)  # Get addressing mode bits
    x = X(operand)  # Get indexed addressing bit
    b = 0  # Format 4 doesn't use base relative
    p = 0  # Format 4 doesn't use PC relative
    e = 1  # Format 4 has e=1

    # Get target address from symbol table
    label = operand.replace("#", "").replace("@", "").replace(",X", "")
    address = symtab.get(label, 0)
    
    # Construct object code
    objcode = int(inst[op], 16) & 0xFC | (n << 1) | i  # Combine opcode with ni bits
    flags = (x << 3) | (b << 2) | (p << 1) | e  # Combine flag bits
    return f"{objcode:02X}{flags:X}{address:05X}", address  # Format as 8-digit hex and return address



# Function to handle Format 4F instructions (special conditional operations)
def format4F(opcode, operand, inst, symtab):
    opcode_val = int(inst[opcode], 16)  # Get base opcode (8 bits)
    opcode_high = (opcode_val >> 2) & 0x3F  # Keep top 6 bits
    
    tokens = operand.split(",")
    if len(tokens) == 2:
        reg = "A"  # Default register if not specified
        symbol = tokens[0]
        flag = tokens[1]
    elif len(tokens) == 3:
        reg = tokens[0]
        symbol = tokens[1]
        flag = tokens[2]
    
    reg_num = registers.get(reg, 0)  # Get register number (4 bits)
    
    # Map flags to 2-bit codes
    flag_map = {'Z': 0, 'N': 1, 'C': 2}
    flag_bits = flag_map.get(flag.upper(), 3)  # Default to 3 for unknown flags
    
    # Get target address from symbol table
    target = symtab.get(symbol, 0)
    
    # Combine all components
    combined = (opcode_high << 20) | (reg_num << 16) | (flag_bits << 14) | target
    return f"{combined:08X}", target  # Return 8-digit hex and target address

# Main function to generate object code based on instruction type
def objectcode(opcode, operand, inst, symtab, next_addr, base_addr):
    if opcode == 'RSUB':  # Special case for RSUB
        return '4F0000', None
   
    elif opcode.endswith('F'):  # Handle Format 4F instructions
        return format4F(opcode, operand, inst, symtab)
    elif opcode.startswith('+'):  # Format 4 instructions
        code, maddr = format4(opcode, operand, inst, symtab)
        return code, maddr
    elif opcode in ['CLEAR', 'TIXR']:  # Format 2 instructions
        return format2(opcode, operand, inst), None
    elif opcode in inst:  # Format 3 instructions
        return format3(opcode, operand, inst, symtab, next_addr, base_addr), None
    elif opcode == 'WORD':  # WORD directive
        return f"{int(operand):06X}", None
    elif operand.startswith("C'"):  # Character constant
        return ''.join(f"{ord(c):02X}" for c in operand[2:-1]), None
    elif operand.startswith("X'"):  # Hexadecimal constant
        return operand[2:-1], None
    return "", None  # Default case

# Function to write HTME (Header, Text, Modification, End) records to file
def htme(prog_name, start_addr, end_addr, records, mrecord):
    with open('HTME.txt', 'w') as htme:
        # Write Header record
        htme.write(f"H.{prog_name}.{start_addr:06X}.{end_addr - start_addr:06X}\n")
        # Write Text records
        for start, text in records:
            htme.write(f"T.{start:06X}.{len(text)//2:02X}.{text}\n")
        # Write Modification records
        for m in mrecord:
            htme.write(f"{m}\n")
        # Write End record
        htme.write(f"E{start_addr:06X}\n")

# Function to write object codes to output file
def objcodes(lines_out):
    with open('out_pass2.txt', 'w') as obj:
        for line in lines_out:
            obj.write(line + "\n")

# Main function to calculate object codes for all instructions
def calcobjcodes():
    inst = instructionset()  # Load instruction set
    symtab = symbtable()  # Load symbol table
    lines = []

    # Read intermediate file from pass1
    with open('out_pass1.txt', 'r') as f:
        for line in f:
            if line.strip():
                lines.append(line.strip())

    # Get program information from first and last lines
    prog_name = lines[0].split()[1].ljust(6, 'X')  # Program name padded to 6 chars
    start_addr = int(lines[0].split()[0], 16)  # Starting address
    end_addr = int(lines[-1].split()[0], 16)  # Ending address
    base = 0  # Base register value
    rec_parts = []  # Text records
    mrecord = []  # Modification records
    lines_arr = []  # Output lines
    current_record = ""  # Current text record being built
    start = None  # Starting address of current text record

    # Process each line of intermediate code
    for i in range(len(lines)):
        line_arr = lines[i].split()
        try:
            loc = int(line_arr[0], 16)  # Get location counter
        except ValueError:
            continue

        # Find next valid location (skipping comments, etc.)
        for x in range(i + 1, len(lines)):
            try:
                next_loc = int(lines[x].split()[0], 16)
                break
            except ValueError:
                continue
        else:
            next_loc = loc  # Default if no next valid location

        # Parse line components
        label = ""
        operand = ""
        if len(line_arr) == 4:
            l, label, opcode, operand = line_arr
        elif len(line_arr) == 3:
            l, opcode, operand = line_arr
        elif len(line_arr) == 2:
            l, opcode = line_arr

        # Handle BASE directive
        if opcode == 'BASE':
            base = symtab.get(operand, 0)
            lines_arr.append(f"     {label:<6}{opcode:<10}{operand:<10} \n")
            continue

        # Handle START and END directives
        if opcode in ['START', 'END']:
            lines_arr.append(f"{loc:04X} {label:<6}{opcode:<10}{operand:<10} \n")
            continue

        # Generate object code for instruction
        objcode, m_addr = objectcode(opcode, operand, inst, symtab, next_loc, base)
        lines_arr.append(f"{loc:04X} {label:<6}{opcode:<10}{operand:<10}  {objcode}\n")

        # Build text records
        if objcode:
            if start is None:  # Start new text record
                start = loc

            # Check if adding this object code would exceed max length (60 chars = 30 bytes)
            if len(current_record + objcode) > 60:
                rec_parts.append((start, current_record))  # Save current record
                current_record = objcode  # Start new record
                start = loc
            else:
                current_record += objcode  # Add to current record

            # Add modification record if needed (for extended format addresses)
            if m_addr is not None and not (opcode.startswith('+') and operand.startswith('#')):
                mrecord.append(f"M.{loc+1:06X}.05")

        # Handle RESW and RESB by breaking current text record
        if opcode in ['RESW', 'RESB']:
            if current_record:
                rec_parts.append((start, current_record))
                current_record = ""
                start = None

    # Add any remaining object code to final text record
    if current_record:
        rec_parts.append((start, current_record))

    return prog_name, start_addr, end_addr, rec_parts, mrecord, lines_arr

# Function to generate HTME file
def pass2_htme():
    prog_name, start_addr, end_addr, records, mrecord, _ = calcobjcodes()
    htme(prog_name, start_addr, end_addr, records, mrecord)

# Function to generate object code listing
def pass2_obj_code():
    _, _, _, _, _, out_lines = calcobjcodes()
    objcodes(out_lines)


def pass2():
    instructionset()  
    symbtable() 
    pass2_obj_code()  
    pass2_htme()  

if __name__ == "__main__":
    pass2()