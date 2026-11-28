import os
import sys

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101",
    "!A": "0110001", "-D": "0001111", "-A": "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}

DEST = {
    "": "000", "M": "001", "D": "010", "MD": "011", "DM": "011",
    "A": "100", "AM": "101", "MA": "101", "AD": "110", "DA": "110",
    "AMD": "111", "ADM": "111", "MAD": "111", "MDA": "111", "DAM": "111", "DMA": "111",
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}


def predefined_symbols():
    table = {
        "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
        "SCREEN": 16384, "KBD": 24576,
    }
    for i in range(16):
        table["R" + str(i)] = i
    return table


def clean_lines(text):
    lines = []
    for raw in text.splitlines():
        line = raw.split("//")[0].replace(" ", "").replace("\t", "")
        if line:
            lines.append(line)
    return lines


def first_pass(lines, table):
    labels = {}
    instructions = []
    for line in lines:
        if line.startswith("(") and line.endswith(")"):
            name = line[1:-1]
            table[name] = len(instructions)
            labels[name] = len(instructions)
        else:
            instructions.append(line)
    return instructions, labels


def translate_c(line):
    dest, jump = "", ""
    if "=" in line:
        dest, line = line.split("=", 1)
    if ";" in line:
        line, jump = line.split(";", 1)
    return "111" + COMP[line] + DEST[dest] + JUMP[jump]


def second_pass(instructions, table):
    variables = {}
    next_address = 16
    output = []
    for line in instructions:
        if line.startswith("@"):
            symbol = line[1:]
            if symbol.isdigit():
                value = int(symbol)
            else:
                if symbol not in table:
                    table[symbol] = next_address
                    variables[symbol] = next_address
                    next_address += 1
                value = table[symbol]
            output.append(format(value, "016b"))
        else:
            output.append(translate_c(line))
    return output, variables


def write_symbols(path, labels, variables):
    with open(path, "w") as f:
        f.write("Labels\n")
        for name, address in labels.items():
            f.write(f"{name} {address}\n")
        f.write("Variables\n")
        for name, address in variables.items():
            f.write(f"{name} {address}\n")


def assemble(asm_path):
    with open(asm_path) as f:
        lines = clean_lines(f.read())
    table = predefined_symbols()
    instructions, labels = first_pass(lines, table)
    binary, variables = second_pass(instructions, table)
    hack_path = os.path.splitext(asm_path)[0] + ".hack"
    with open(hack_path, "w") as f:
        f.write("\n".join(binary) + "\n")
    symbols_path = os.path.join(os.path.dirname(os.path.abspath(asm_path)), "symbols.txt")
    write_symbols(symbols_path, labels, variables)
    print(f"{asm_path} -> {hack_path} ({len(binary)} instructions)")
    print(f"Symbols saved to {symbols_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    assemble(sys.argv[1])
