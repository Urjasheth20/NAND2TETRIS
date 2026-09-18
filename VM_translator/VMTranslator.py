import sys

from Parser import Parser
from CodeWriter import CodeWriter


def main():

    input_file = sys.argv[1]

    output_file = input_file.replace(".vm", ".asm")

    parser = Parser(input_file)
    writer = CodeWriter(output_file)

    while True:

        parser.advance()

        if parser.current_command is None:
            break

        command_type = parser.command_type()

        # -------------------------
        # PUSH
        # -------------------------

        if command_type == "C_PUSH":

            segment = parser.arg1()
            index = parser.arg2()

            writer.write_push_pop(
                "C_PUSH",
                segment,
                index
            )

        # -------------------------
        # POP
        # -------------------------

        elif command_type == "C_POP":

            segment = parser.arg1()
            index = parser.arg2()

            writer.write_push_pop(
                "C_POP",
                segment,
                index
            )

        # -------------------------
        # ARITHMETIC
        # -------------------------

        elif command_type == "C_ARITHMETIC":

            command = parser.arg1()

            writer.write_arithmetic(command)

    parser.close()
    writer.close()


if __name__ == "__main__":
    main()