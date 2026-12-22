#!/usr/bin/env bash
cd "$(dirname "$0")/../.."
for s in 101 102 103 104 105; do
  uv run --frozen python results/edd-check/edd_run.py main2-rule-daily-load95 $s results/edd-check > results/edd-check/$s.log 2>&1 &
done
wait
touch results/edd-check/done
