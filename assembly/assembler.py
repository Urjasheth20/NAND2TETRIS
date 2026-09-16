
import sys

from parser import Parser
from symbol_table import SymbolTable
from code import Code


def assemble(input_file, output_file):

    # ==================================================
    # PASS 1
    # Find all labels and store their ROM addresses
    # ==================================================

    parser = Parser(input_file)
    symbol_table = SymbolTable()

    rom_address = 0

    while parser.advance():

        instruction_type = parser.instruction_type()

        if instruction_type == "L_INSTRUCTION":

            # Example:
            # (LOOP)
            #
            # If LOOP appears at ROM address 10:
            # LOOP -> 10

            symbol = parser.symbol()

            if not symbol_table.contains(symbol):
                symbol_table.add_entry(symbol, rom_address)

        else:

            # A-instructions and C-instructions
            # occupy one ROM location
            rom_address += 1

    parser.close()

    # ==================================================
    # PASS 2
    # Translate instructions into binary
    # ==================================================

    parser = Parser(input_file)
    code = Code()

    # Variables start at RAM address 16
    next_variable_address = 16

    output = open(output_file, "w")

    while parser.advance():

        instruction_type = parser.instruction_type()

        # ==================================================
        # A-INSTRUCTION
        # ==================================================

        if instruction_type == "A_INSTRUCTION":

            symbol = parser.symbol()

            # ----------------------------------------------
            # Case 1: @123
            # ----------------------------------------------

            if symbol.isdigit():

                address = int(symbol)

            # ----------------------------------------------
            # Case 2: @LOOP
            # or predefined symbol such as @SCREEN
            # ----------------------------------------------

            elif symbol_table.contains(symbol):

                address = symbol_table.get_address(symbol)

            # ----------------------------------------------
            # Case 3: New variable
            # ----------------------------------------------

            else:

                address = next_variable_address

                symbol_table.add_entry(
                    symbol,
                    address
                )

                next_variable_address += 1

            # Convert address to 15-bit binary
            binary_address = format(address, "015b")

            # A-instruction starts with 0
            machine_code = "0" + binary_address

            output.write(machine_code + "\n")

        # ==================================================
        # C-INSTRUCTION
        # ==================================================

        elif instruction_type == "C_INSTRUCTION":

            dest = parser.dest()
            comp = parser.comp()
            jump = parser.jump()

            # Convert each field into binary
            comp_binary = code.comp(comp)
            dest_binary = code.dest(dest)
            jump_binary = code.jump(jump)

            # Hack C-instruction format:
            #
            # 111 a c c c c c c d d d j j j
            #
            # 111 + comp + dest + jump

            machine_code = (
                "111"
                + comp_binary
                + dest_binary
                + jump_binary
            )

            output.write(machine_code + "\n")

        # ==================================================
        # L-INSTRUCTION
        # ==================================================

        elif instruction_type == "L_INSTRUCTION":

            # Labels do not generate machine code
            continue

    output.close()
    parser.close()


# ======================================================
# PROGRAM ENTRY POINT
# ======================================================

if __name__ == "__main__":

    # Expected:
    #
    # python3 assembler.py input.asm output.hack

    if len(sys.argv) != 3:

        print("Usage:")
        print("python3 assembler.py input.asm output.hack")

        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    assemble(
        input_file,
        output_file
    )

    print("Assembly successful!")
    print("Input :", input_file)
    print("Output:", output_file)
