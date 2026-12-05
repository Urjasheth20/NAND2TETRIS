from Jacktokeniser import Jacktokeniser
from html import escape
from SymbolTable import SymbolTable

class JackParser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0
        self.output = []
        self.indent = 0

        # The symbol table tracks class and subroutine variables.
        self.symbol_table = SymbolTable()
        self.class_name = None

        self.keyword_constants = {
            "true", "false", "null", "this"
        }

        self.binary_ops = {
            "+", "-", "*", "/", "&", "|",
            "<", ">", "="
        }

        self.unary_ops = {"-", "~"}

        self.statements = {
            "let", "if", "while", "do", "return"
        }

    # -------------------------------------------------
    # BASIC TOKEN OPERATIONS
    # -------------------------------------------------

    def has_more_tokens(self):
        return self.index < len(self.tokens)

    def peek(self, offset=0):
        pos = self.index + offset

        if pos < len(self.tokens):
            return self.tokens[pos]

        return None

    def current(self):
        return self.peek()

    def advance(self):
        token = self.current()

        if token is not None:
            self.index += 1

        return token

    def check(self, value):
        token = self.current()
        return token is not None and token[1] == value

    def expect(self, value):
        token = self.current()

        if token is None or token[1] != value:
            raise SyntaxError(
                f"Expected '{value}', got '{token}' "
                f"at token index {self.index}"
            )

        self.write_token()

    # -------------------------------------------------
    # XML OUTPUT
    # -------------------------------------------------

    def open_tag(self, tag):
        self.output.append(
            "  " * self.indent + f"<{tag}>"
        )
        self.indent += 1

    def close_tag(self, tag):
        self.indent -= 1
        self.output.append(
            "  " * self.indent + f"</{tag}>"
        )

    def write_token(self):
        token = self.advance()

        if token is None:
            raise SyntaxError("Unexpected end of input")

        token_type, value = token

        tag_map = {
            "KEYWORD": "keyword",
            "SYMBOL": "symbol",
            "IDENTIFIER": "identifier",
            "INT_CONST": "integerConstant",
            "STRING_CONST": "stringConstant"
        }

        if token_type not in tag_map:
            raise SyntaxError(f"Unknown token type: {token_type}")

        tag = tag_map[token_type]
        value = escape(value, quote=False)

        self.output.append(
            "  " * self.indent
            + f"<{tag}> {value} </{tag}>"
        )

    def parse(self):
        self.compile_class()

        if self.has_more_tokens():
            raise SyntaxError(
                f"Unexpected token after class: {self.current()}"
            )

        return "\n".join(self.output)

    # -------------------------------------------------
    # CLASS
    # -------------------------------------------------

    def compile_class(self):
        self.open_tag("class")

        self.expect("class")

        # Save the class name; it is needed for the implicit "this"
        # argument when compiling methods.
        class_token = self.current()
        if class_token is None or class_token[0] != "IDENTIFIER":
            raise SyntaxError("Expected class name")
        self.class_name = class_token[1]
        self.write_token()

        self.expect("{")

        while self.check("static") or self.check("field"):
            self.compile_class_var_dec()

        while (
            self.check("constructor")
            or self.check("function")
            or self.check("method")
        ):
            self.compile_subroutine()

        self.expect("}")
        self.close_tag("class")

    # -------------------------------------------------
    # CLASS VARIABLES
    # -------------------------------------------------

    def compile_class_var_dec(self):
        self.open_tag("classVarDec")

        # Read the declaration kind: static or field.
        kind = self.current()[1].upper()
        self.write_token()

        # Read and remember the declared type.
        type_token = self.current()
        if type_token is None:
            raise SyntaxError("Expected variable type")
        var_type = type_token[1]
        self.compile_type()

        # A declaration may contain several names:
        # field int x, y, z;
        while True:
            name_token = self.current()
            if name_token is None or name_token[0] != "IDENTIFIER":
                raise SyntaxError("Expected class variable name")

            name = name_token[1]
            self.write_token()
            self.symbol_table.define(name, var_type, kind)

            if not self.check(","):
                break
            self.write_token()

        self.expect(";")
        self.close_tag("classVarDec")   

    # -------------------------------------------------
    # TYPES
    # -------------------------------------------------

    def compile_type(self):
        if (
            self.check("int")
            or self.check("char")
            or self.check("boolean")
        ):
            self.write_token()

        elif (
            self.current() is not None
            and self.current()[0] == "IDENTIFIER"
        ):
            self.write_token()

        else:
            raise SyntaxError(
                f"Invalid type: {self.current()}"
            )

    # -------------------------------------------------
    # SUBROUTINES
    # -------------------------------------------------

    def compile_subroutine(self):
        self.open_tag("subroutineDec")

        # Every subroutine gets a fresh subroutine scope.
        self.symbol_table.start_subroutine()

        subroutine_kind = self.current()[1]

        # In a method, argument 0 is reserved for the current object.
        if subroutine_kind == "method":
            self.symbol_table.define("this", self.class_name, "ARG")

        self.write_token()       # constructor/function/method

        if self.check("void"):
            self.write_token()
        else:
            self.compile_type()

        self.write_token()       # Subroutine name

        self.expect("(")
        self.compile_parameter_list()
        self.expect(")")

        self.compile_subroutine_body()

        self.close_tag("subroutineDec")

    def compile_parameter_list(self):
        self.open_tag("parameterList")

        if not self.check(")"):
            while True:
                type_token = self.current()
                if type_token is None:
                    raise SyntaxError("Expected parameter type")
                var_type = type_token[1]
                self.compile_type()

                name_token = self.current()
                if name_token is None or name_token[0] != "IDENTIFIER":
                    raise SyntaxError("Expected parameter name")
                name = name_token[1]
                self.write_token()

                self.symbol_table.define(name, var_type, "ARG")

                if not self.check(","):
                    break
                self.write_token()

        self.close_tag("parameterList")

    def compile_subroutine_body(self):
        self.open_tag("subroutineBody")

        self.expect("{")

        while self.check("var"):
            self.compile_var_dec()

        self.compile_statements()

        self.expect("}")
        self.close_tag("subroutineBody")

    # -------------------------------------------------
    # LOCAL VARIABLES
    # -------------------------------------------------

    def compile_var_dec(self):
        self.open_tag("varDec")

        self.write_token()       # var

        type_token = self.current()
        if type_token is None:
            raise SyntaxError("Expected local variable type")
        var_type = type_token[1]
        self.compile_type()

        # A var declaration can declare multiple local variables.
        while True:
            name_token = self.current()
            if name_token is None or name_token[0] != "IDENTIFIER":
                raise SyntaxError("Expected local variable name")

            name = name_token[1]
            self.write_token()
            self.symbol_table.define(name, var_type, "VAR")

            if not self.check(","):
                break
            self.write_token()

        self.expect(";")
        self.close_tag("varDec")

    # -------------------------------------------------
    # STATEMENTS
    # -------------------------------------------------

    def compile_statements(self):
        self.open_tag("statements")

        while (
            self.current() is not None
            and self.current()[1] in self.statements
        ):
            statement = self.current()[1]

            if statement == "let":
                self.compile_let()

            elif statement == "if":
                self.compile_if()

            elif statement == "while":
                self.compile_while()

            elif statement == "do":
                self.compile_do()

            elif statement == "return":
                self.compile_return()

        self.close_tag("statements")

    # -------------------------------------------------
    # LET STATEMENT
    # -------------------------------------------------

    def compile_let(self):
        self.open_tag("letStatement")

        self.write_token()       # let
        self.write_token()       # Variable name

        if self.check("["):
            self.write_token()
            self.compile_expression()
            self.expect("]")

        self.expect("=")
        self.compile_expression()

        self.expect(";")
        self.close_tag("letStatement")

    # -------------------------------------------------
    # IF STATEMENT
    # -------------------------------------------------

    def compile_if(self):
        self.open_tag("ifStatement")

        self.write_token()       # if

        self.expect("(")
        self.compile_expression()
        self.expect(")")

        self.expect("{")
        self.compile_statements()
        self.expect("}")

        if self.check("else"):
            self.write_token()

            self.expect("{")
            self.compile_statements()
            self.expect("}")

        self.close_tag("ifStatement")

    # -------------------------------------------------
    # WHILE STATEMENT
    # -------------------------------------------------

    def compile_while(self):
        self.open_tag("whileStatement")

        self.write_token()       # while

        self.expect("(")
        self.compile_expression()
        self.expect(")")

        self.expect("{")
        self.compile_statements()
        self.expect("}")

        self.close_tag("whileStatement")

    # -------------------------------------------------
    # DO STATEMENT
    # -------------------------------------------------

    def compile_do(self):
        self.open_tag("doStatement")

        self.write_token()       # do
        self.compile_subroutine_call()

        self.expect(";")
        self.close_tag("doStatement")

    # -------------------------------------------------
    # RETURN STATEMENT
    # -------------------------------------------------

    def compile_return(self):
        self.open_tag("returnStatement")

        self.write_token()       # return

        if not self.check(";"):
            self.compile_expression()

        self.expect(";")
        self.close_tag("returnStatement")

    # -------------------------------------------------
    # EXPRESSIONS
    # -------------------------------------------------

    def compile_expression(self):
        self.open_tag("expression")

        self.compile_term()

        while (
            self.current() is not None
            and self.current()[1] in self.binary_ops
        ):
            self.write_token()
            self.compile_term()

        self.close_tag("expression")

    # -------------------------------------------------
    # TERMS
    # -------------------------------------------------

    def compile_term(self):
        self.open_tag("term")

        token = self.current()

        if token is None:
            raise SyntaxError("Unexpected end of expression")

        token_type, value = token

        # Integer, string or keyword constant
        if token_type in ("INT_CONST", "STRING_CONST"):
            self.write_token()

        elif (
            token_type == "KEYWORD"
            and value in self.keyword_constants
        ):
            self.write_token()

        # Parenthesized expression
        elif value == "(":
            self.write_token()
            self.compile_expression()
            self.expect(")")

        # Unary operation
        elif value in self.unary_ops:
            self.write_token()
            self.compile_term()

        # Identifier: array, subroutine call or variable
        elif token_type == "IDENTIFIER":

            next_token = self.peek(1)

            if next_token is not None and next_token[1] == "[":
                self.write_token()
                self.write_token()
                self.compile_expression()
                self.expect("]")

            elif (
                next_token is not None
                and next_token[1] in ("(", ".")
            ):
                self.compile_subroutine_call()

            else:
                self.write_token()

        else:
            raise SyntaxError(
                f"Invalid term: {token} at index {self.index}"
            )

        self.close_tag("term")

    # -------------------------------------------------
    # SUBROUTINE CALL
    # -------------------------------------------------

    def compile_subroutine_call(self):
        self.write_token()       # Class/object/subroutine name

        if self.check("."):
            self.write_token()
            self.write_token()   # Subroutine name

        self.expect("(")
        self.compile_expression_list()
        self.expect(")")

    # -------------------------------------------------
    # EXPRESSION LIST
    # -------------------------------------------------

    def compile_expression_list(self):
        self.open_tag("expressionList")

        if not self.check(")"):
            self.compile_expression()

            while self.check(","):
                self.write_token()
                self.compile_expression()

        self.close_tag("expressionList")




tokeniser = Jacktokeniser("Main.jack")

parser = JackParser(tokeniser.tokens)

xml_output = parser.parse()


with open("Main.xml", "w") as file:
    file.write(xml_output)

print("Parsing complete!")