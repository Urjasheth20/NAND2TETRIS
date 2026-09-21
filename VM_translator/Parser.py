class Parser:

    def __init__(self, filename):
        self.file = open(filename, "r")
        self.current_command = None

    def advance(self):
        while True:
            line = self.file.readline()

            if not line:
                self.current_command = None
                return

            line = line.split("//")[0].strip()

            if line:
                self.current_command = line
                return

    def command_type(self):
        parts = self.current_command.split()

        if parts[0] == "push":
            return "C_PUSH"

        elif parts[0] == "pop":
            return "C_POP"

        elif parts[0] in [
            "add", "sub", "neg",
            "eq", "gt", "lt",
            "and", "or", "not"
        ]:
            return "C_ARITHMETIC"

        elif parts[0] == "label":
            return "C_LABEL"

        elif parts[0] == "goto":
            return "C_GOTO"

        elif parts[0] == "if-goto":
            return "C_IF"

        elif parts[0] == "function":
            return "C_FUNCTION"

        elif parts[0] == "call":
            return "C_CALL"

        elif parts[0] == "return":
            return "C_RETURN"

        return None

    def arg1(self):
        parts = self.current_command.split()

        if self.command_type() == "C_ARITHMETIC":
            return parts[0]

        return parts[1]

    def arg2(self):
        parts = self.current_command.split()
        return int(parts[2])

    def close(self):
        self.file.close()