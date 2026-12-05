
class SymbolTable:

    def __init__(self):

        # Stores class-level variables
        self.class_scope = {}

        # Stores subroutine-level variables
        self.subroutine_scope = {}

        # Keeps track of the next index for each kind
        self.counts = {
            "STATIC": 0,
            "FIELD": 0,
            "ARG": 0,
            "VAR": 0
        }

    # -----------------------------------------
    # START A NEW SUBROUTINE
    # -----------------------------------------

    def start_subroutine(self):

        # Clear previous subroutine variables
        self.subroutine_scope.clear()

        # Reset only argument and local variable counts
        self.counts["ARG"] = 0
        self.counts["VAR"] = 0

    # -----------------------------------------
    # DEFINE A NEW VARIABLE
    # -----------------------------------------

    def define(self, name, var_type, kind):

        kind = kind.upper()

        if kind not in self.counts:
            raise ValueError(f"Invalid variable kind: {kind}")

        # Decide which dictionary to use
        if kind in ("STATIC", "FIELD"):
            scope = self.class_scope
        else:
            scope = self.subroutine_scope

        # Assign the next available index
        index = self.counts[kind]

        # Store variable information
        scope[name] = {
            "type": var_type,
            "kind": kind,
            "index": index
        }

        # Increment the counter
        self.counts[kind] += 1

    # -----------------------------------------
    # RETURN NUMBER OF VARIABLES OF A KIND
    # -----------------------------------------

    def var_count(self, kind):

        kind = kind.upper()

        return self.counts.get(kind, 0)

    # -----------------------------------------
    # FIND A VARIABLE
    # -----------------------------------------

    def _lookup(self, name):

        # Subroutine scope takes priority
        if name in self.subroutine_scope:
            return self.subroutine_scope[name]

        # Otherwise check class scope
        if name in self.class_scope:
            return self.class_scope[name]

        return None

    # -----------------------------------------
    # GET VARIABLE KIND
    # -----------------------------------------

    def kind_of(self, name):

        entry = self._lookup(name)

        if entry is None:
            return None

        return entry["kind"]

    # -----------------------------------------
    # GET VARIABLE TYPE
    # -----------------------------------------

    def type_of(self, name):

        entry = self._lookup(name)

        if entry is None:
            return None

        return entry["type"]

    # -----------------------------------------
    # GET VARIABLE INDEX
    # -----------------------------------------

    def index_of(self, name):

        entry = self._lookup(name)

        if entry is None:
            return None

        return entry["index"]
