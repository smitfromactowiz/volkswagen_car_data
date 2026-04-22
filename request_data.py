import requests
import json
from lxml import html

def getPageData(url,params=None,headers=None):
    data = requests.get(url,params=params,headers=headers)

    return data
