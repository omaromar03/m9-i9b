import os
os.environ['NEO4J_URI'] = 'bolt://localhost:7688'
os.environ['NEO4J_PASSWORD'] = 'testtest'
import load_fixture

if __name__ == '__main__':
    load_fixture.main()
