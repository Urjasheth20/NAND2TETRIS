class CodeWriter:

    def __init__(self, output_file):
        self.file = open(output_file, "w")
        self.file_name = ""
        self.label_count = 0
        self.current_function = ""

    # ---------------------------------------------------------
    # Helper: write assembly instruction
    # ---------------------------------------------------------

    def write(self, code):
        self.file.write(code + "\n")

    # ---------------------------------------------------------
    # Helper: push value currently in D register onto stack
    # ---------------------------------------------------------

    def write_push_d(self):
        self.write("@SP")
        self.write("A=M")
        self.write("M=D")
        self.write("@SP")
        self.write("M=M+1")

    # ---------------------------------------------------------
    # Helper: push a constant value
    # ---------------------------------------------------------

    def write_push_value(self, value):
        self.write(f"@{value}")
        self.write("D=A")
        self.write_push_d()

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

        # =====================================================
        # PUSH
        # =====================================================

        if command == "C_PUSH":

            # -------------------------------------------------
            # constant
            # -------------------------------------------------

            if segment == "constant":

                self.write_push_constant(index)

            # -------------------------------------------------
            # local / argument / this / that
            # -------------------------------------------------

            elif segment in ["local", "argument", "this", "that"]:

                base = {
                    "local": "LCL",
                    "argument": "ARG",
                    "this": "THIS",
                    "that": "THAT"
                }[segment]

                self.write(f"@{base}")
                self.write("D=M")

                self.write(f"@{index}")
                self.write("A=D+A")
                self.write("D=M")

                self.write_push_d()

            # -------------------------------------------------
            # temp
            # temp 0 -> R5
            # temp 7 -> R12
            # -------------------------------------------------

            elif segment == "temp":

                address = 5 + index

                self.write(f"@R{address}")
                self.write("D=M")

                self.write_push_d()

            # -------------------------------------------------
            # pointer
            # pointer 0 -> THIS
            # pointer 1 -> THAT
            # -------------------------------------------------

            elif segment == "pointer":

                if index == 0:
                    self.write("@THIS")
                else:
                    self.write("@THAT")

                self.write("D=M")

                self.write_push_d()

            # -------------------------------------------------
            # static
            # -------------------------------------------------

            elif segment == "static":

                self.write(f"@{self.file_name}.{index}")
                self.write("D=M")

                self.write_push_d()

        # =====================================================
        # POP
        # =====================================================

        elif command == "C_POP":

            # -------------------------------------------------
            # local / argument / this / that
            # -------------------------------------------------

            if segment in ["local", "argument", "this", "that"]:

                base = {
                    "local": "LCL",
                    "argument": "ARG",
                    "this": "THIS",
                    "that": "THAT"
                }[segment]

                # Calculate destination address
                self.write(f"@{base}")
                self.write("D=M")

                self.write(f"@{index}")
                self.write("D=D+A")

                # Store address temporarily in R13
                self.write("@R13")
                self.write("M=D")

                # Pop stack
                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                # Store value at calculated address
                self.write("@R13")
                self.write("A=M")
                self.write("M=D")

            # -------------------------------------------------
            # temp
            # -------------------------------------------------

            elif segment == "temp":

                address = 5 + index

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                self.write(f"@R{address}")
                self.write("M=D")

            # -------------------------------------------------
            # pointer
            # -------------------------------------------------

            elif segment == "pointer":

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                if index == 0:
                    self.write("@THIS")
                else:
                    self.write("@THAT")

                self.write("M=D")

            # -------------------------------------------------
            # static
            # -------------------------------------------------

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

        # =====================================================
        # Binary operations
        # =====================================================

        if command in ["add", "sub", "and", "or"]:

            # SP--
            self.write("@SP")
            self.write("AM=M-1")

            # y -> D
            self.write("D=M")

            # x is at SP-1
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

        # =====================================================
        # Unary operations
        # =====================================================

        elif command in ["neg", "not"]:

            self.write("@SP")
            self.write("A=M-1")

            if command == "neg":
                self.write("M=-M")

            elif command == "not":
                self.write("M=!M")

        # =====================================================
        # Comparison operations
        # =====================================================

        elif command in ["eq", "gt", "lt"]:

            true_label = f"TRUE_{self.label_count}"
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

            # Jump if condition is true
            self.write(f"@{true_label}")

            if command == "eq":
                self.write("D;JEQ")

            elif command == "gt":
                self.write("D;JGT")

            elif command == "lt":
                self.write("D;JLT")

            # False -> 0
            self.write("@SP")
            self.write("A=M-1")
            self.write("M=0")

            self.write(f"@{end_label}")
            self.write("0;JMP")

            # True -> -1
            self.write(f"({true_label})")
            self.write("@SP")
            self.write("A=M-1")
            self.write("M=-1")

            # End
            self.write(f"({end_label})")

    # ---------------------------------------------------------
    # Bootstrap code
    # ---------------------------------------------------------

    def write_init(self):

        # SP = 256
        self.write("@256")
        self.write("D=A")
        self.write("@SP")
        self.write("M=D")

        # call Sys.init
        self.write_call("Sys.init", 0)

    # ---------------------------------------------------------
    # Label
    # ---------------------------------------------------------

    def write_label(self, label):

        if self.current_function:
            label = f"{self.current_function}${label}"

        self.write(f"({label})")

    # ---------------------------------------------------------
    # Goto
    # ---------------------------------------------------------

    def write_goto(self, label):

        if self.current_function:
            label = f"{self.current_function}${label}"

        self.write(f"@{label}")
        self.write("0;JMP")

    # ---------------------------------------------------------
    # If-goto
    # ---------------------------------------------------------

    def write_if(self, label):

        if self.current_function:
            label = f"{self.current_function}${label}"

        self.write("@SP")
        self.write("AM=M-1")
        self.write("D=M")

        self.write(f"@{label}")
        self.write("D;JNE")

    # ---------------------------------------------------------
    # Function
    # ---------------------------------------------------------

    def write_function(self, name, nlocals):

        self.current_function = name

        # Function label
        self.write(f"({name})")

        # Initialize local variables to 0
        for _ in range(nlocals):
            self.write_push_value(0)

    # ---------------------------------------------------------
    # Call
    # ---------------------------------------------------------

    def write_call(self, name, nargs):

        # Generate unique return address
        return_label = f"RET_{self.label_count}"
        self.label_count += 1

        # -----------------------------------------------------
        # Push return address
        # -----------------------------------------------------

        self.write(f"@{return_label}")
        self.write("D=A")
        self.write_push_d()

        # -----------------------------------------------------
        # Save LCL, ARG, THIS, THAT
        # -----------------------------------------------------

        for segment in ["LCL", "ARG", "THIS", "THAT"]:

            self.write(f"@{segment}")
            self.write("D=M")
            self.write_push_d()

        # -----------------------------------------------------
        # ARG = SP - nargs - 5
        # -----------------------------------------------------

        self.write("@SP")
        self.write("D=M")

        self.write(f"@{5 + nargs}")
        self.write("D=D-A")

        self.write("@ARG")
        self.write("M=D")

        # -----------------------------------------------------
        # LCL = SP
        # -----------------------------------------------------

        self.write("@SP")
        self.write("D=M")

        self.write("@LCL")
        self.write("M=D")

        # -----------------------------------------------------
        # goto function
        # -----------------------------------------------------

        self.write(f"@{name}")
        self.write("0;JMP")

        # -----------------------------------------------------
        # Return address label
        # -----------------------------------------------------

        self.write(f"({return_label})")

    # ---------------------------------------------------------
    # Return
    # ---------------------------------------------------------

    def write_return(self):

        # -----------------------------------------------------
        # FRAME = LCL
        # R13 = FRAME
        # -----------------------------------------------------

        self.write("@LCL")
        self.write("D=M")

        self.write("@R13")
        self.write("M=D")

        # -----------------------------------------------------
        # RET = *(FRAME - 5)
        # R14 = RET
        # -----------------------------------------------------

        self.write("@5")
        self.write("A=D-A")
        self.write("D=M")

        self.write("@R14")
        self.write("M=D")

        # -----------------------------------------------------
        # *ARG = pop()
        # -----------------------------------------------------

        self.write("@SP")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@ARG")
        self.write("A=M")
        self.write("M=D")

        # -----------------------------------------------------
        # SP = ARG + 1
        # -----------------------------------------------------

        self.write("@ARG")
        self.write("D=M+1")

        self.write("@SP")
        self.write("M=D")

        # -----------------------------------------------------
        # THAT = *(FRAME - 1)
        # -----------------------------------------------------

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@THAT")
        self.write("M=D")

        # -----------------------------------------------------
        # THIS = *(FRAME - 2)
        # -----------------------------------------------------

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@THIS")
        self.write("M=D")

        # -----------------------------------------------------
        # ARG = *(FRAME - 3)
        # -----------------------------------------------------

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@ARG")
        self.write("M=D")

        # -----------------------------------------------------
        # LCL = *(FRAME - 4)
        # -----------------------------------------------------

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@LCL")
        self.write("M=D")

        # -----------------------------------------------------
        # goto RET
        # -----------------------------------------------------

        self.write("@R14")
        self.write("A=M")
        self.write("0;JMP")

    # ---------------------------------------------------------
    # Set VM file name
    # ---------------------------------------------------------

    def set_file_name(self, filename):

        self.file_name = filename

    # ---------------------------------------------------------
    # Close output file
    # ---------------------------------------------------------

    def close(self):

        self.file.close()