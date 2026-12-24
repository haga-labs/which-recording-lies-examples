#!/bin/bash
mkdir -p /logs/verifier
python3 /tests/grade.py /tests/key.json /app/answer.json /logs/verifier/reward.json
