class Parser:

    def __init__(self, filename):
        self.file = open(filename, "r")
        self.current_command = None

    def has_more_commands(self):
        return True

    def advance(self):
        while True:
            line = self.file.readline()

            if not line:
                self.current_command = None
                return

            # Remove comments and whitespace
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

        elif parts[0] in ["add", "sub", "neg", "eq", "gt", "lt",
                          "and", "or", "not"]:
            return "C_ARITHMETIC"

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