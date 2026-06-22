import os
import sys
import pytest

os.environ['NEO4J_URI'] = 'bolt://localhost:7688'
os.environ['NEO4J_PASSWORD'] = 'testtest'

if __name__ == '__main__':
    # Run pytest with verbose output
    sys.exit(pytest.main(['-v', 'tests/']))
