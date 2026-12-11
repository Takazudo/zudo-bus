"""Read KiCad source without invoking pcbnew or refilling zones."""
import json
import re


def sexpr(path):
    tokens = iter(re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', path.read_text()))

    def parse(token):
        if token != '(':
            return json.loads(token) if token.startswith('"') else token
        result = []
        for child in tokens:
            if child == ')':
                return result
            result.append(parse(child))
        raise ValueError('Unclosed S-expression')

    return parse(next(tokens))


def nodes(node, key):
    return [n for n in node if isinstance(n, list) and n and n[0] == key]


def only(node, key):
    found = nodes(node, key)
    if len(found) != 1:
        raise ValueError('Expected one ' + key)
    return found[0]
