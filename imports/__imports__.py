#main part
import aiogram
from typing import Dict, List, Optional, Any, Union, Tuple
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command, StateFilter
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
import json
import os
import sys
from datetime import datetime, timedelta
import time
import base64
from PIL import Image
import io
import logging
import uuid
from dotenv import load_dotenv

#qwen part
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import undetected_chromedriver as uc
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup, Tag

#async part
import threading
import queue
import asyncio
from concurrent.futures import ThreadPoolExecutor, as_completed
import re

#multithreaded browser part
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict, deque
from queue import Queue, Empty