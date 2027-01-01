"""流程自檢：建一個方塊並匯出，確認 run.sh、common.py、輸出路徑都通"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(); p = Part('smoke'); p.box((0, 0, .5), (1, 1, 1), mat('plain', '4E8C7A')); export([p.done()], 'smoke')
