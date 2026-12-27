#!/usr/bin/env bash
# Reward 1 only if every test passes.
mkdir -p /logs/verifier
echo 0 > /logs/verifier/reward.txt
if cd /app && PYTHONPATH=/app python3 -B /tests/test_text_tools.py; then
    echo 1 > /logs/verifier/reward.txt
fi
