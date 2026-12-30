#!/usr/bin/env bash
# Puts the case's billing exports in the run's working directory.
set -euo pipefail
cp "$(dirname "$0")/../fixtures/ea-cost-focus-1.0-excerpt.csv" ./focus-export.csv
cp "$(dirname "$0")/../fixtures/google-flex-commitment.jsonl" ./google-cloud-export.jsonl
