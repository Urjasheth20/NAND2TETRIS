class Parser:

    def __init__(self, filename):
        self.file = open(filename, "r")
        self.current_instruction = None

    # Read the next instruction from the file
    def advance(self):
        while True:
            line = self.file.readline()

            # End of file
            if line == "":
                self.current_instruction = None
                return False

            # Remove comments
            line = line.split("//")[0]

            # Remove whitespace
            line = line.strip()

            # Ignore empty lines
            if line != "":
                self.current_instruction = line
                return True

    # Return the type of the current instruction
    def instruction_type(self):

        if self.current_instruction.startswith("@"):
            return "A_INSTRUCTION"

        elif self.current_instruction.startswith("("):
            return "L_INSTRUCTION"

        else:
            return "C_INSTRUCTION"

    # Return the symbol of an A-instruction or L-instruction
    def symbol(self):

        instruction_type = self.instruction_type()

        if instruction_type == "A_INSTRUCTION":
            return self.current_instruction[1:]

        elif instruction_type == "L_INSTRUCTION":
            return self.current_instruction[1:-1]

        return None

    # Return the destination part of a C-instruction
    def dest(self):

        if "=" in self.current_instruction:
            return self.current_instruction.split("=")[0]

        return None

    # Return the computation part of a C-instruction
    def comp(self):

        instruction = self.current_instruction

        # Remove destination
        if "=" in instruction:
            instruction = instruction.split("=")[1]

        # Remove jump
        if ";" in instruction:
            instruction = instruction.split(";")[0]

        return instruction

    # Return the jump part of a C-instruction
    def jump(self):

        if ";" in self.current_instruction:
            return self.current_instruction.split(";")[1]

        return None

    # Close the input file
    def close(self):
        self.file.close()
