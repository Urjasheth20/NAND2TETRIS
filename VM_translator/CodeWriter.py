class CodeWriter:

    def __init__(self, output_file):
        self.file = open(output_file, "w")

    def write_push_constant(self, value):

        self.file.write(f"@{value}\n")
        self.file.write("D=A\n")

        self.file.write("@SP\n")
        self.file.write("A=M\n")
        self.file.write("M=D\n")

        self.file.write("@SP\n")
        self.file.write("M=M+1\n")

    def close(self):
        self.file.close()