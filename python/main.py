import sys

from desktop_infra.app import run

raise SystemExit(run(smoke_test="--smoke-test" in sys.argv))
