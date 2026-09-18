class CodeWriter:

    def __init__(self, output_file):
        self.file = open(output_file, "w")
        self.file_name = ""

        # Used for generating unique labels
        self.label_count = 0

    # ---------------------------------------------------------
    # Helper: write assembly
    # ---------------------------------------------------------

    def write(self, code):
        self.file.write(code + "\n")

    # ---------------------------------------------------------
    # Push constant
    # ---------------------------------------------------------

    def write_push_constant(self, value):

        self.write(f"@{value}")
        self.write("D=A")

        self.write("@SP")
        self.write("A=M")
        self.write("M=D")

        self.write("@SP")
        self.write("M=M+1")

    # ---------------------------------------------------------
    # Push / Pop
    # ---------------------------------------------------------

    def write_push_pop(self, command, segment, index):

        # =========================
        # PUSH
        # =========================

        if command == "C_PUSH":

            # -------------------------
            # constant
            # -------------------------

            if segment == "constant":

                self.write_push_constant(index)

            # -------------------------
            # local / argument / this / that
            # -------------------------

            elif segment in ["local", "argument", "this", "that"]:

                base = {
                    "local": "LCL",
                    "argument": "ARG",
                    "this": "THIS",
                    "that": "THAT"
                }[segment]

                # RAM[base + index] -> D
                self.write(f"@{base}")
                self.write("D=M")

                self.write(f"@{index}")
                self.write("A=D+A")
                self.write("D=M")

                # D -> stack
                self.write("@SP")
                self.write("A=M")
                self.write("M=D")

                # SP++
                self.write("@SP")
                self.write("M=M+1")

            # -------------------------
            # temp
            # temp 0 -> RAM[5]
            # temp 1 -> RAM[6]
            # ...
            # temp 7 -> RAM[12]
            # -------------------------

            elif segment == "temp":

                address = 5 + index

                self.write(f"@R{address}")
                self.write("D=M")

                self.write("@SP")
                self.write("A=M")
                self.write("M=D")

                self.write("@SP")
                self.write("M=M+1")

            # -------------------------
            # pointer
            #
            # pointer 0 -> THIS
            # pointer 1 -> THAT
            # -------------------------

            elif segment == "pointer":

                if index == 0:
                    self.write("@THIS")
                else:
                    self.write("@THAT")

                self.write("D=M")

                self.write("@SP")
                self.write("A=M")
                self.write("M=D")

                self.write("@SP")
                self.write("M=M+1")

            # -------------------------
            # static
            # -------------------------

            elif segment == "static":

                self.write(f"@{self.file_name}.{index}")
                self.write("D=M")

                self.write("@SP")
                self.write("A=M")
                self.write("M=D")

                self.write("@SP")
                self.write("M=M+1")

        # =========================
        # POP
        # =========================

        elif command == "C_POP":

            # -------------------------
            # local / argument / this / that
            # -------------------------

            if segment in ["local", "argument", "this", "that"]:

                base = {
                    "local": "LCL",
                    "argument": "ARG",
                    "this": "THIS",
                    "that": "THAT"
                }[segment]

                # Calculate destination address
                # R13 = base + index

                self.write(f"@{base}")
                self.write("D=M")

                self.write(f"@{index}")
                self.write("D=D+A")

                self.write("@R13")
                self.write("M=D")

                # Pop stack
                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                # Store value
                self.write("@R13")
                self.write("A=M")
                self.write("M=D")

            # -------------------------
            # temp
            # -------------------------

            elif segment == "temp":

                address = 5 + index

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                self.write(f"@R{address}")
                self.write("M=D")

            # -------------------------
            # pointer
            # -------------------------

            elif segment == "pointer":

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                if index == 0:
                    self.write("@THIS")
                else:
                    self.write("@THAT")

                self.write("M=D")

            # -------------------------
            # static
            # -------------------------

            elif segment == "static":

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                self.write(f"@{self.file_name}.{index}")
                self.write("M=D")

    # ---------------------------------------------------------
    # Arithmetic / Logical commands
    # ---------------------------------------------------------

    def write_arithmetic(self, command):

        # -------------------------
        # Binary operations
        # add, sub, and, or
        # -------------------------

        if command in ["add", "sub", "and", "or"]:

            # SP--
            # y = stack[SP-1]
            self.write("@SP")
            self.write("AM=M-1")
            self.write("D=M")

            # x = stack[SP-1]
            self.write("@SP")
            self.write("A=M-1")

            if command == "add":
                self.write("M=M+D")

            elif command == "sub":
                self.write("M=M-D")

            elif command == "and":
                self.write("M=M&D")

            elif command == "or":
                self.write("M=M|D")

        # -------------------------
        # Unary operations
        # neg, not
        # -------------------------

        elif command in ["neg", "not"]:

            self.write("@SP")
            self.write("A=M-1")

            if command == "neg":
                self.write("M=-M")

            elif command == "not":
                self.write("M=!M")

        # -------------------------
        # Comparison
        # eq, gt, lt
        # -------------------------

        elif command in ["eq", "gt", "lt"]:

            true_label = f"TRUE_{self.label_count}"
            false_label = f"FALSE_{self.label_count}"
            end_label = f"END_{self.label_count}"

            self.label_count += 1

            # SP--
            self.write("@SP")
            self.write("AM=M-1")

            # y -> D
            self.write("D=M")

            # x - y
            self.write("@SP")
            self.write("A=M-1")
            self.write("D=M-D")

            # Jump depending on command

            if command == "eq":
                self.write(f"@{true_label}")
                self.write("D;JEQ")

            elif command == "gt":
                self.write(f"@{true_label}")
                self.write("D;JGT")

            elif command == "lt":
                self.write(f"@{true_label}")
                self.write("D;JLT")

            # False
            self.write("@SP")
            self.write("A=M-1")
            self.write("M=0")

            self.write(f"@{end_label}")
            self.write("0;JMP")

            # True
            self.write(f"({true_label})")
            self.write("@SP")
            self.write("A=M-1")
            self.write("M=-1")

            # End
            self.write(f"({end_label})")

    # ---------------------------------------------------------
    # Set the VM file name
    # ---------------------------------------------------------

    def set_file_name(self, filename):

        self.file_name = filename

    # ---------------------------------------------------------
    # Close output file
    # ---------------------------------------------------------

    def close(self):

        self.file.close()