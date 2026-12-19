"""Where the game lives. On Windows: C:/OT_Gabbana (or set OT_ROOT). Originals come from Backup_NeonCity when it exists."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
_cands = [os.environ.get('OT_ROOT'), '/home/claude/otg/src/ot-gabbana/OT_Gabbana', 'C:/OT_Gabbana', 'D:/OT_Gabbana']
ROOT = next((c for c in _cands if c and os.path.isdir(c)), 'C:/OT_Gabbana')
BK = os.path.join(ROOT, 'Backup_NeonCity')


def orig(name, live):
    p = os.path.join(BK, name)
    return p if os.path.exists(p) else os.path.join(ROOT, live)


DAT = orig('Tibia.dat', 'Cliente/data/things/860/Tibia.dat')
SPR = orig('Tibia.spr', 'Cliente/data/things/860/Tibia.spr')
OTB = orig('items.otb', 'Servidor/data/items/items.otb')
XML = orig('items.xml', 'Servidor/data/items/items.xml')
MAP = orig('Styller_antes_da_neon.otbm', 'Servidor/data/world/Styller.otbm')
SERVER = os.path.join(ROOT, 'Servidor')
