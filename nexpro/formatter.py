"""Conservative, token-preserving whitespace formatting for .pa source."""

from nexpro.lexer import Lexer
from nexpro.parser import Parser


class FormattingLexer(Lexer):
    def __init__(self, source, filename):
        super().__init__(source, filename)
        self.literal_lines = set()

    def string(self):
        start = self.line
        token = super().string()
        if start != self.line:
            self.literal_lines.update(range(start, self.line + 1))
        return token


def format_source(source, filename):
    lexer = FormattingLexer(source, filename)
    Parser(lexer.tokenize(), filename).parse()

    result = []
    lines = source.split("\n")
    for number, line in enumerate(lines, 1):
        if number < len(lines):
            line += "\n"
        if number in lexer.literal_lines:
            result.append(line)
            continue
        content = line.rstrip("\r\n")
        ending = line[len(content):]
        body = content.lstrip(" \t")
        indentation = content[:len(content) - len(body)]
        result.append((indentation.expandtabs(4) + body).rstrip(" \t") + ending)

    formatted = "".join(result).rstrip("\r\n")
    ending = "\r\n" if "\r\n" in source else "\n"
    return formatted + ending if formatted else ""
