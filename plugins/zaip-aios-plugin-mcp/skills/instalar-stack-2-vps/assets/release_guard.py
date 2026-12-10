"""Fixed command entry point for paired hosts. Every publication requires the node role lock."""
import os
from pathlib import Path
import sys

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('one forced release policy required')
    node=Path(__file__).resolve().parents[1]/'node.py'
    os.execv(sys.executable,[sys.executable,'-IB',str(node),'release',sys.argv[1]])
