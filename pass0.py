import re

def generate_intermediate_file(input_filename="input_text.txt", intermediate_filename="intermediate.txt"):
    try:
        with open(input_filename, 'r') as infile, open(intermediate_filename, 'w') as outfile:
            for line in infile:
                # Remove comments (after ';') and strip whitespace
                line = re.split(r';', line)[0].strip()
                
                # Skip empty lines
                if not line:
                    continue
                
                # Remove leading line numbers (digits at start of line)
                line = re.sub(r'^\s*\d+\s*', '', line)
                
                # Write the cleaned line to output
                outfile.write(line + '\n')
                
        print(f"Intermediate file generated: '{intermediate_filename}'")
        
    except FileNotFoundError:
        print(f"Error: Input file '{input_filename}' not found.")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    generate_intermediate_file()