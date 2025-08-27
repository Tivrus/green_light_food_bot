"""
Модуль для работы с браузерами
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *
from .browser_manager import BrowserManager

__all__ = ['BrowserManager']
