#!/usr/bin/env bash
set -e
echo "Running tests..."
python3 test_checker.py
echo
echo "Worked example..."
python3 checker.py --reference examples/policy.txt --answer examples/answer.txt
