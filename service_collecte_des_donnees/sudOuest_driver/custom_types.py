from typing import List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service


ChromeWebDriver = webdriver.Chrome
ChromeService = Service

StringList = List[str]
OptionalString = Optional[str]

# Types pour la base de données
# Les documents MongoDB sont généralement des dictionnaires en Python.
MongoDocument = dict
