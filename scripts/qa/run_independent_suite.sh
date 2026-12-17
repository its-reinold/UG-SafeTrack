#!/usr/bin/env bash
set -euo pipefail

expected_dialect="${UGS_EXPECTED_DB_DIALECT:-postgresql}"
report_name="${UGS_TEST_REPORT:-qa-independent.xml}"

if [[ ! "$report_name" =~ ^[A-Za-z0-9._-]+\.xml$ ]]; then
  echo "ERROR: UGS_TEST_REPORT must be a simple XML filename." >&2
  exit 2
fi

python scripts/qa/verify_test_environment.py --expected-dialect "$expected_dialect"
mkdir -p test-results

pytest_args=(
  "-q"
  "--junitxml=test-results/${report_name}"
)

if [[ "${UGS_EXCLUDE_POSTGRES_TESTS:-0}" == "1" ]]; then
  pytest_args+=("-m" "not postgres")
fi

coverage run --source=app -m pytest "${pytest_args[@]}"
coverage report --show-missing
