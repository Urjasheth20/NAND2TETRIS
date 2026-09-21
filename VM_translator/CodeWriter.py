class CodeWriter:

    def __init__(self, output_file):
        self.file = open(output_file, "w")
        self.file_name = ""
        self.label_count = 0
        self.current_function = ""

    def write(self, code):
        self.file.write(code + "\n")

    def write_push_d(self):
        self.write("@SP")
        self.write("A=M")
        self.write("M=D")
        self.write("@SP")
        self.write("M=M+1")

    def write_push_value(self, value):
        self.write(f"@{value}")
        self.write("D=A")
        self.write_push_d()

    def write_push_constant(self, value):

        self.write(f"@{value}")
        self.write("D=A")

        self.write("@SP")
        self.write("A=M")
        self.write("M=D")

        self.write("@SP")
        self.write("M=M+1")

    def write_push_pop(self, command, segment, index):

        if command == "C_PUSH":

            if segment == "constant":

                self.write_push_constant(index)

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

            elif segment == "temp":

                address = 5 + index

                self.write(f"@R{address}")
                self.write("D=M")

                self.write_push_d()

            elif segment == "pointer":

                if index == 0:
                    self.write("@THIS")
                else:
                    self.write("@THAT")

                self.write("D=M")

                self.write_push_d()

            elif segment == "static":

                self.write(f"@{self.file_name}.{index}")
                self.write("D=M")

                self.write_push_d()

        elif command == "C_POP":

            if segment in ["local", "argument", "this", "that"]:

                base = {
                    "local": "LCL",
                    "argument": "ARG",
                    "this": "THIS",
                    "that": "THAT"
                }[segment]

                self.write(f"@{base}")
                self.write("D=M")

                self.write(f"@{index}")
                self.write("D=D+A")

                self.write("@R13")
                self.write("M=D")

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                self.write("@R13")
                self.write("A=M")
                self.write("M=D")

            elif segment == "temp":

                address = 5 + index

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                self.write(f"@R{address}")
                self.write("M=D")

            elif segment == "pointer":

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                if index == 0:
                    self.write("@THIS")
                else:
                    self.write("@THAT")

                self.write("M=D")

            elif segment == "static":

                self.write("@SP")
                self.write("AM=M-1")
                self.write("D=M")

                self.write(f"@{self.file_name}.{index}")
                self.write("M=D")

    def write_arithmetic(self, command):

        if command in ["add", "sub", "and", "or"]:

            self.write("@SP")
            self.write("AM=M-1")
            self.write("D=M")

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

        elif command in ["neg", "not"]:

            self.write("@SP")
            self.write("A=M-1")

            if command == "neg":
                self.write("M=-M")

            elif command == "not":
                self.write("M=!M")

        elif command in ["eq", "gt", "lt"]:

            true_label = f"TRUE_{self.label_count}"
            end_label = f"END_{self.label_count}"

            self.label_count += 1

            self.write("@SP")
            self.write("AM=M-1")
            self.write("D=M")

            self.write("@SP")
            self.write("A=M-1")
            self.write("D=M-D")

            self.write(f"@{true_label}")

            if command == "eq":
                self.write("D;JEQ")

            elif command == "gt":
                self.write("D;JGT")

            elif command == "lt":
                self.write("D;JLT")

            self.write("@SP")
            self.write("A=M-1")
            self.write("M=0")

            self.write(f"@{end_label}")
            self.write("0;JMP")

            self.write(f"({true_label})")
            self.write("@SP")
            self.write("A=M-1")
            self.write("M=-1")

            self.write(f"({end_label})")

    def write_label(self, label):

        if self.current_function:
            label = f"{self.current_function}${label}"

        self.write(f"({label})")

    def write_goto(self, label):

        if self.current_function:
            label = f"{self.current_function}${label}"

        self.write(f"@{label}")
        self.write("0;JMP")

    def write_if(self, label):

        if self.current_function:
            label = f"{self.current_function}${label}"

        self.write("@SP")
        self.write("AM=M-1")
        self.write("D=M")

        self.write(f"@{label}")
        self.write("D;JNE")

    def write_function(self, name, nlocals):

        self.current_function = name

        self.write(f"({name})")

        for _ in range(nlocals):
            self.write_push_value(0)

    def write_call(self, name, nargs):

        return_label = f"RET_{self.label_count}"
        self.label_count += 1

        self.write(f"@{return_label}")
        self.write("D=A")
        self.write_push_d()

        for segment in ["LCL", "ARG", "THIS", "THAT"]:

            self.write(f"@{segment}")
            self.write("D=M")
            self.write_push_d()

        self.write("@SP")
        self.write("D=M")

        self.write(f"@{5 + nargs}")
        self.write("D=D-A")

        self.write("@ARG")
        self.write("M=D")

        self.write("@SP")
        self.write("D=M")

        self.write("@LCL")
        self.write("M=D")

        self.write(f"@{name}")
        self.write("0;JMP")

        self.write(f"({return_label})")

    def write_return(self):

        self.write("@LCL")
        self.write("D=M")

        self.write("@R13")
        self.write("M=D")

        self.write("@5")
        self.write("A=D-A")
        self.write("D=M")

        self.write("@R14")
        self.write("M=D")

        self.write("@SP")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@ARG")
        self.write("A=M")
        self.write("M=D")

        self.write("@ARG")
        self.write("D=M+1")

        self.write("@SP")
        self.write("M=D")

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@THAT")
        self.write("M=D")

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@THIS")
        self.write("M=D")

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@ARG")
        self.write("M=D")

        self.write("@R13")
        self.write("AM=M-1")
        self.write("D=M")

        self.write("@LCL")
        self.write("M=D")

        self.write("@R14")
        self.write("A=M")
        self.write("0;JMP")

    def set_file_name(self, filename):
        self.file_name = filename

    def close(self):
        self.file.close()