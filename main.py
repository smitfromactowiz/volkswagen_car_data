import json
import requests 
from request_data import getPageData
from concurrent.futures import ThreadPoolExecutor, as_completed
from db import insert_into_db, create_table
from concurrent.futures import ThreadPoolExecutor


# Base API to fetch car listing pages
BaseUrl="https://v3-111-2.gsl.feature-app.io/bff/car/search"

headers = {
    'accept': '*/*',
    'accept-language': 'en-US,en;q=0.9',
    'origin': 'https://www.volkswagen.co.uk',
    'priority': 'u=1, i',
    'referer': 'https://www.volkswagen.co.uk/',
    'sec-ch-ua': '"Google Chrome";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'cross-site',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36',
}
# Initial params to get pagination info
params = {
    't_manuf': 'BQ',
    't_reserved': 'false',
    'sort': 'DATE_OFFER',
    'sortdirection': 'ASC',
    'pageitems': '12',
    'page': '1',
    'country': 'GB',
    'endpoint': '{"endpoint":{"type":"publish","country":"gb","language":"en","content":"onehub_pkw","envName":"prod","testScenarioId":null},"signature":"ZWQcGYMemGx1hkFO4sq/vKJYYBJSVGPXQR7rMDs6BpE="}',
    'language': 'en',
    'market': 'passenger',
    'oneapiKey': 'nOqkwPxxu8ViK9aaHvTkglzVZAlX4yIx',
    'dataVersion': '640B4505742CCF6F343556C288EFEC22',
}

# First request to get total number of pages
response = requests.get(BaseUrl, params=params, headers=headers)
page_data  = json.loads(response.text)
last_index  = page_data.get('meta').get('pageMax')



def fetch_page(page):
    local_params = params.copy()
    local_params["page"] = page
    
    response = requests.get(BaseUrl, params=local_params, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        cars = data.get("cars", [])
        
        return [
            car.get("key")
            for car in cars
        ]
    return []

# Collect all car keys using multithreading
carKeyList = []
max_pages = last_index   # set a reasonable limit (avoid infinite loop)
counter=0
with ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(fetch_page, i) for i in range(1, max_pages+1)]
    
    for future in as_completed(futures):
        counter+=1
        print(counter)
        result = future.result()
        if result:
            carKeyList.extend(result)


create_table() # ensure DB table exists


headers = {
    'accept': '*/*',
    'accept-language': 'en-US,en;q=0.9',
    'origin': 'https://www.volkswagen.co.uk',
    'priority': 'u=1, i',
    'referer': 'https://www.volkswagen.co.uk/',
    'sec-ch-ua': '"Google Chrome";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'cross-site',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
}

params = {
    'key': 'R0JSMDA0ODgwMDcxODQ0MjAyNQ=',
    'country': 'GB',
    'endpoint': '{"endpoint":{"type":"publish","country":"gb","language":"en","content":"onehub_pkw","envName":"prod","testScenarioId":null},"signature":"ZWQcGYMemGx1hkFO4sq/vKJYYBJSVGPXQR7rMDs6BpE="}',
    'language': 'en',
    'market': 'passenger',
    'oneapiKey': 'nOqkwPxxu8ViK9aaHvTkglzVZAlX4yIx',
    'dataVersion': '640B4505742CCF6F343556C288EFEC22',
}

# API for individual car details
PageDetailsUrl = "https://v3-111-2.gsl.feature-app.io/bff/car/get"
c = 0
def car_data(key):
    global c

    local_params = params.copy()
    local_params['key'] = key

    response = getPageData(PageDetailsUrl, params=local_params, headers=headers)

    if not response:
        return
    all_data = response.json()
    c += 1
    print(c)

    # Basic info
    car_type = all_data.get('carTypeLabel')
    car_name = all_data.get('title')
    sub_title = (all_data.get('subtitle') or {}).get('value')

    # Dealer info
    dealer_data = all_data.get('dealer') or {}
    deler = {
        'name': (dealer_data.get('name') or {}).get('value'),
        'phone': (dealer_data.get('phone') or {}).get('value'),
        'address': (
            (dealer_data.get('street') or {}).get('value', '') +
            (dealer_data.get('zip') or {}).get('value', '') +
            (dealer_data.get('city') or {}).get('value', '')
        )
    }

    # Engine info
    motor = all_data.get('motor') or {}
    fule = (motor.get('fuel') or {}).get('value')
    capacity = (motor.get('capacity') or {}).get('value')
    power_kw = (
        (motor.get('powerKw') or {}).get('value', '') +
        (motor.get('powerKw') or {}).get('unit', '')
    )
    color = ((all_data.get('color') or {}).get('out') or {}).get('value')
    
    # Images list
    images = [i.get('href') for i in all_data.get('images', []) if i.get('href')]

     # Price info
    price_data = all_data.get('parsedPrice') or {}
    price = price_data.get('value')
    price_unit = price_data.get('unit')

     # Vehicle metadata
    vehicle_data = {
        'engine': f"{fule}|{power_kw}" if fule or power_kw else None,
        'model_year': (all_data.get('modelyear') or {}).get('value'),
        'drive_type': (all_data.get('drive') or {}).get('value'),
        'gear_type': (all_data.get('gear') or {}).get('value'),
        'noise_level': all_data.get('noiseLevel')
    }

    # Equipment details (nested structure)
    equipment_tabs = [{
        e.get('headline'): {
            i.get('headline'): ",".join(v.get('text') for v in i.get('values', []))
            for i in e.get('items', [])
        }
    } for e in all_data.get('equipmentTabs', []) if e.get('items')]
    finance = (all_data.get('hypermediaFinancing') or {}).get('default') or {}

    data = {
        'car-type': car_type,
        'car_name': car_name,
        'sub_title': sub_title,
        'capacity': capacity,
        'delers': deler,
        'fule': fule,
        'color': color,
        'images': images,
        'price': price,
        'price_unit': price_unit,
        'vehicle_data': vehicle_data,
        'equipment': equipment_tabs,
        'finance': finance
    }
    return data

# Fetch all car details in parallel
with ThreadPoolExecutor(max_workers=10) as executor:
    result = executor.map(car_data, carKeyList)
    for r in result:
        if not r:
            continue
        insert_into_db(r)