import sys
import os

from Parser import Parser
from CodeWriter import CodeWriter


def main():

    input_file = sys.argv[1]

    output_file = input_file.replace(".vm", ".asm")

    parser = Parser(input_file)
    writer = CodeWriter(output_file)

    file_name = os.path.basename(input_file).replace(".vm", "")
    writer.set_file_name(file_name)

    while True:

        parser.advance()

        if parser.current_command is None:
            break

        command_type = parser.command_type()

        if command_type == "C_PUSH":

            segment = parser.arg1()
            index = parser.arg2()

            writer.write_push_pop(
                "C_PUSH",
                segment,
                index
            )

        elif command_type == "C_POP":

            segment = parser.arg1()
            index = parser.arg2()

            writer.write_push_pop(
                "C_POP",
                segment,
                index
            )

        elif command_type == "C_ARITHMETIC":

            command = parser.arg1()

            writer.write_arithmetic(command)

        elif command_type == "C_LABEL":

            label = parser.arg1()

            writer.write_label(label)

        elif command_type == "C_GOTO":

            label = parser.arg1()

            writer.write_goto(label)

        elif command_type == "C_IF":

            label = parser.arg1()

            writer.write_if(label)

        elif command_type == "C_FUNCTION":

            function_name = parser.arg1()
            nlocals = parser.arg2()

            writer.write_function(
                function_name,
                nlocals
            )

        elif command_type == "C_CALL":

            function_name = parser.arg1()
            nargs = parser.arg2()

            writer.write_call(
                function_name,
                nargs
            )

        elif command_type == "C_RETURN":

            writer.write_return()

    parser.close()
    writer.close()


if __name__ == "__main__":
    main()