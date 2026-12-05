import os
import sys
import xml.etree.ElementTree as ET

from SymbolTable import SymbolTable
from VMWriter import VMWriter


def text(element):
    """Token value of a leaf element. Parser.py writes '<tag> value </tag>',
    so one padding space is removed from each side."""
    value = element.text or ""
    if element.tag == "stringConstant":
        return value[1:-1]          # keep spaces that belong to the string
    return value.strip()


class CodeGenerator:
    """Reads the XML produced by Parser.py and writes VM code."""

    def __init__(self, xml_file):
        self.root = ET.parse(xml_file).getroot()      # <class> element
        self.xml_dir = os.path.dirname(os.path.abspath(xml_file))
        self.symbols = SymbolTable()
        self.writer = None
        self.class_name = None
        self.label_count = 0

        self.op_commands = {
            "+": "add", "-": "sub", "&": "and", "|": "or",
            "<": "lt", ">": "gt", "=": "eq",
        }
        self.kind_to_segment = {
            "STATIC": "static", "FIELD": "this",
            "ARG": "argument", "VAR": "local",
        }

    # ---------------------------------------------
    # helpers
    # ---------------------------------------------

    def new_label(self, prefix):
        label = f"{prefix}_{self.label_count}"
        self.label_count += 1
        return label

    def push_var(self, name):
        kind = self.symbols.kind_of(name)
        if kind is None:
            raise NameError(f"Undefined variable: {name}")
        self.writer.write_push(self.kind_to_segment[kind],
                               self.symbols.index_of(name))

    def pop_var(self, name):
        kind = self.symbols.kind_of(name)
        if kind is None:
            raise NameError(f"Undefined variable: {name}")
        self.writer.write_pop(self.kind_to_segment[kind],
                              self.symbols.index_of(name))

    # ---------------------------------------------
    # class
    # ---------------------------------------------

    def generate(self):
        children = list(self.root)
        # The class name is the first identifier directly under <class>.
        self.class_name = text(
            next(c for c in children if c.tag == "identifier")
        )

        vm_path = os.path.join(self.xml_dir, self.class_name + ".vm")
        self.writer = VMWriter(vm_path)

        for child in children:
            if child.tag == "classVarDec":
                self.compile_class_var_dec(child)

        for child in children:
            if child.tag == "subroutineDec":
                self.compile_subroutine(child)

        self.writer.close()
        return vm_path

    def compile_class_var_dec(self, node):
        children = list(node)
        kind = text(children[0]).upper()          # STATIC or FIELD
        var_type = text(children[1])
        for child in children[2:]:
            if child.tag == "identifier":
                self.symbols.define(text(child), var_type, kind)

    # ---------------------------------------------
    # subroutines
    # ---------------------------------------------

    def compile_subroutine(self, node):
        self.symbols.start_subroutine()

        children = list(node)
        sub_kind = text(children[0])              # constructor/function/method
        name = text(children[2])

        if sub_kind == "method":
            self.symbols.define("this", self.class_name, "ARG")

        for child in children:
            if child.tag == "parameterList":
                self.compile_parameter_list(child)

        body = next(c for c in children if c.tag == "subroutineBody")
        body_children = list(body)

        # Declare all locals first, so the local count is known.
        for child in body_children:
            if child.tag == "varDec":
                self.compile_var_dec(child)

        n_locals = self.symbols.var_count("VAR")
        self.writer.write_function(f"{self.class_name}.{name}", n_locals)

        if sub_kind == "constructor":
            self.writer.write_push("constant", self.symbols.var_count("FIELD"))
            self.writer.write_call("Memory.alloc", 1)
            self.writer.write_pop("pointer", 0)
        elif sub_kind == "method":
            self.writer.write_push("argument", 0)
            self.writer.write_pop("pointer", 0)

        for child in body_children:
            if child.tag == "statements":
                self.compile_statements(child)

    def compile_parameter_list(self, node):
        # Children look like: type name , type name ...  (commas are symbols)
        items = [c for c in node if c.tag != "symbol"]
        for i in range(0, len(items), 2):
            self.symbols.define(text(items[i + 1]), text(items[i]), "ARG")

    def compile_var_dec(self, node):
        children = list(node)
        var_type = text(children[1])
        for child in children[2:]:
            if child.tag == "identifier":
                self.symbols.define(text(child), var_type, "VAR")

    # ---------------------------------------------
    # statements
    # ---------------------------------------------

    def compile_statements(self, node):
        for statement in node:
            if statement.tag == "letStatement":
                self.compile_let(statement)
            elif statement.tag == "ifStatement":
                self.compile_if(statement)
            elif statement.tag == "whileStatement":
                self.compile_while(statement)
            elif statement.tag == "doStatement":
                self.compile_do(statement)
            elif statement.tag == "returnStatement":
                self.compile_return(statement)

    def compile_let(self, node):
        children = list(node)
        name = text(children[1])
        expressions = [c for c in children if c.tag == "expression"]

        if text(children[2]) == "[":
            # let a[i] = expr;
            self.push_var(name)
            self.compile_expression(expressions[0])
            self.writer.write_arithmetic("add")

            self.compile_expression(expressions[1])
            self.writer.write_pop("temp", 0)
            self.writer.write_pop("pointer", 1)
            self.writer.write_push("temp", 0)
            self.writer.write_pop("that", 0)
        else:
            self.compile_expression(expressions[0])
            self.pop_var(name)

    def compile_if(self, node):
        children = list(node)
        condition = next(c for c in children if c.tag == "expression")
        blocks = [c for c in children if c.tag == "statements"]

        else_label = self.new_label("IF_FALSE")
        end_label = self.new_label("IF_END")

        self.compile_expression(condition)
        self.writer.write_arithmetic("not")
        self.writer.write_if(else_label)

        self.compile_statements(blocks[0])
        self.writer.write_goto(end_label)

        self.writer.write_label(else_label)
        if len(blocks) == 2:
            self.compile_statements(blocks[1])
        self.writer.write_label(end_label)

    def compile_while(self, node):
        children = list(node)
        condition = next(c for c in children if c.tag == "expression")
        body = next(c for c in children if c.tag == "statements")

        start_label = self.new_label("WHILE_START")
        end_label = self.new_label("WHILE_END")

        self.writer.write_label(start_label)
        self.compile_expression(condition)
        self.writer.write_arithmetic("not")
        self.writer.write_if(end_label)

        self.compile_statements(body)
        self.writer.write_goto(start_label)
        self.writer.write_label(end_label)

    def compile_do(self, node):
        # children: do, <call tokens...>, ;
        self.compile_call(list(node)[1:])
        self.writer.write_pop("temp", 0)          # discard return value

    def compile_return(self, node):
        expressions = [c for c in node if c.tag == "expression"]
        if expressions:
            self.compile_expression(expressions[0])
        else:
            self.writer.write_push("constant", 0)
        self.writer.write_return()

    # ---------------------------------------------
    # expressions
    # ---------------------------------------------

    def compile_expression(self, node):
        children = list(node)
        self.compile_term(children[0])

        # children: term (op term)*
        for i in range(1, len(children), 2):
            op = text(children[i])
            self.compile_term(children[i + 1])

            if op == "*":
                self.writer.write_call("Math.multiply", 2)
            elif op == "/":
                self.writer.write_call("Math.divide", 2)
            else:
                self.writer.write_arithmetic(self.op_commands[op])

    def compile_term(self, node):
        children = list(node)
        first = children[0]

        if first.tag == "integerConstant":
            self.writer.write_push("constant", int(text(first)))

        elif first.tag == "stringConstant":
            string = text(first)
            self.writer.write_push("constant", len(string))
            self.writer.write_call("String.new", 1)
            for ch in string:
                self.writer.write_push("constant", ord(ch))
                self.writer.write_call("String.appendChar", 2)

        elif first.tag == "keyword":
            word = text(first)
            if word == "true":
                self.writer.write_push("constant", 0)
                self.writer.write_arithmetic("not")
            elif word in ("false", "null"):
                self.writer.write_push("constant", 0)
            elif word == "this":
                self.writer.write_push("pointer", 0)

        elif first.tag == "symbol":
            if text(first) == "(":
                self.compile_expression(children[1])
            else:
                # unary operator followed by a term
                self.compile_term(children[1])
                self.writer.write_arithmetic(
                    "neg" if text(first) == "-" else "not"
                )

        elif first.tag == "identifier":
            if len(children) == 1:
                self.push_var(text(first))

            elif text(children[1]) == "[":
                self.push_var(text(first))
                self.compile_expression(children[2])
                self.writer.write_arithmetic("add")
                self.writer.write_pop("pointer", 1)
                self.writer.write_push("that", 0)

            else:
                self.compile_call(children)

    def compile_call(self, children):
        """children start at the subroutine/class/object name."""
        name = text(children[0])
        expression_list = next(c for c in children if c.tag == "expressionList")
        n_args = 0

        if text(children[1]) == ".":
            sub_name = text(children[2])

            if self.symbols.kind_of(name) is not None:
                # obj.method(...): object is argument 0
                self.push_var(name)
                full_name = f"{self.symbols.type_of(name)}.{sub_name}"
                n_args = 1
            else:
                # Class.function(...) / Class.constructor(...)
                full_name = f"{name}.{sub_name}"
        else:
            # method(...) on the current object
            self.writer.write_push("pointer", 0)
            full_name = f"{self.class_name}.{name}"
            n_args = 1

        for expression in expression_list:
            if expression.tag == "expression":
                self.compile_expression(expression)
                n_args += 1

        self.writer.write_call(full_name, n_args)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python CodeGenerator.py <file.xml>")
        sys.exit(1)

    vm_file = CodeGenerator(sys.argv[1]).generate()
    print(f"Generated {vm_file}")