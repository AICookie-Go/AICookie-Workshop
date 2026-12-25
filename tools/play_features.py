"""Shared opt-in detection for the local player and the M1 generator."""
import re


def uses_services(source: bytes) -> bool:
    """A standalone include opts this source into the optional service adapter."""
    tokens = re.sub(rb'/\*.*?\*/|//[^\n]*|("(?:\\.|[^"\\\n])*")',
                    lambda m: m.group(1) or b' ', source, flags=re.DOTALL)
    return bool(re.search(rb'^[ \t]*#[ \t]*include[ \t]*(?:"play_services\.h"|<play_services\.h>)',
                          tokens, re.MULTILINE))
