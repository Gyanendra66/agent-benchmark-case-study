#!/usr/bin/env bash
set -eu
cat >> /app/text_tools.py <<'CODE'


def longest_word(text):
    return max(text.split(), key=len, default="")
CODE
