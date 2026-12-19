"""Check Qwen Cloud connectivity with one message. Uses provider credits."""
import sys
from cloud import check_provider

if __name__ == "__main__":
    sys.exit(check_provider("QWEN", " ".join(sys.argv[1:]) or None))
