import sys

from .app import run

raise SystemExit(run(smoke_test="--smoke-test" in sys.argv))
