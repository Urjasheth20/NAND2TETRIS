class Jacktokeniser:
    def __init__(self, input_file):
        self.input_file = input_file
        self.tokens = []
        self.index = 0
        self.current_token_index = -1
        self.source = ""
        self.tokenise()
        

    def tokenise(self):
        anynum  = tuple('1234567890')
        anyalp = tuple('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
        KEYWORDS = {
        "class", "constructor", "function", "method",
        "field", "static", "var", "int", "char", "boolean",
        "void", "true", "false", "null", "this",
        "let", "do", "if", "else", "while", "return"
        }
        with open(self.input_file, 'r') as file:
            self.source = file.read()

        self.index = 0
        symbols = set("{}()[].,;+-*/&|<>=~")
        

        while self.index < len(self.source):
            char = self.source[self.index]

            # Skip whitespace
            if char.isspace():
                self.index += 1
                continue

            # Skip single-line comments
            if self.source.startswith("//", self.index):
                while (
                    self.index < len(self.source)
                    and self.source[self.index] != "\n"
                ):
                    self.index += 1
                continue

            # Skip block comments
            if self.source.startswith("/*", self.index):
                end = self.source.find("*/", self.index + 2)

                if end == -1:
                    raise SyntaxError("Unterminated block comment")

                self.index = end + 2
                continue
            if char.isdigit():
                start = self.index
                while (
                    self.index < len(self.source)
                    and self.source[self.index].isdigit()
                ):
                    self.index += 1

                value = self.source[start:self.index]
                range = int(value)
                if(range <= 32767):
                    self.tokens.append(("INT_CONST", value))
                    continue
                raise SyntaxError("INT out of range")


                        
            if char.isalpha() or char == '_':
                 start = self.index
                 while (
                    self.index < len(self.source)
                    and (self.source[self.index].isalpha() or self.source[self.index] == '_')
                ):
                    self.index += 1
                 value = self.source[start:self.index]
                 if value in KEYWORDS:
                     self.tokens.append(("KEYWORD",value))
                     continue
                 self.tokens.append(("IDENTIFIER",value))
                 continue

            # Recognize string constants
            if char == '"':
                self.index += 1
                start = self.index

                while (
                    self.index < len(self.source)
                    and self.source[self.index] != '"'
                ):
                    self.index += 1

                if self.index == len(self.source):
                    raise SyntaxError("Unterminated string constant")

                value = self.source[start:self.index]
                self.tokens.append(("STRING_CONST", value))

                self.index += 1  # Skip closing quote
                continue
                        

            

            # Recognize symbols
            if char in symbols:
                self.tokens.append(("SYMBOL", char))
                self.index += 1
                continue

            # raise error on unidentified shit
            raise SyntaxError("Unidentified shit")

                    

            
    def has_more_tokens(self):
        return self.current_token_index < len(self.tokens)

    def advance(self):
        if self.has_more_tokens():
            self.current_token_index += 1

    def current_token(self):
        if self.has_more_tokens():
            return self.tokens[self.current_token_index]
        return None
