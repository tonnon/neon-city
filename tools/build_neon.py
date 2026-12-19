import sys, os
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import neon, otbm
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
n = otbm.write_map(os.path.join(out, 'neon-city.otbm'), neon.tiles, neon.TOWNS,
                   desc='Neon City - cidade cyberpunk gerada para o OT Gabbana', spawn='neon-city-spawn.xml', house='neon-city-house.xml')
open(os.path.join(out, 'neon-city-spawn.xml'), 'w').write('<?xml version="1.0"?>\n<spawns/>\n')
open(os.path.join(out, 'neon-city-house.xml'), 'w').write('<?xml version="1.0"?>\n<houses/>\n')
print('bytes', n, 'tiles', len(neon.tiles), 'temple', neon.TEMPLE_POS)
