#!/usr/bin/env python3
"""Extract vocabulary lists from Neo4j fixture."""

from neo4j import GraphDatabase

driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'testtest'))

try:
    with driver.session() as session:
        result = session.run('MATCH (c:Cuisine) RETURN c.name ORDER BY c.name')
        cuisines = sorted([row['c.name'] for row in result])
        
        result = session.run('MATCH (i:Ingredient) RETURN i.name ORDER BY i.name')
        ingredients = sorted([row['i.name'] for row in result])
        
        result = session.run('MATCH (a:Author) RETURN a.name ORDER BY a.name')
        authors = sorted([row['a.name'] for row in result])
        
        result = session.run('MATCH (t:Technique) RETURN t.name ORDER BY t.name')
        techniques = sorted([row['t.name'] for row in result])

    print('CUISINES = [')
    for c in cuisines:
        print(f'    "{c}",')
    print(']')
    print()
    print('INGREDIENTS = [')
    for i in ingredients:
        print(f'    "{i}",')
    print(']')
    print()
    print('AUTHORS = [')
    for a in authors:
        print(f'    "{a}",')
    print(']')
    print()
    print('TECHNIQUES = [')
    for t in techniques:
        print(f'    "{t}",')
    print(']')
finally:
    driver.close()
