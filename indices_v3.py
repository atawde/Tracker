import requests
import csv
from datetime import datetime
from bs4 import BeautifulSoup
import logging

indices = {"nifty": "",
           "sensex": "",
           "gold": "",
           "silver": "",
           "usd": ""}

tokens = {"btc": "",
          "eth": "",
          "sol": "",
          "doge": "",
          "ada": "",
          "ewt": "",
          "slr": ""}

def get_webpage(url: str):
    try:
        response = requests.get(url)
        return response.text
    except requests.exceptions.HTTPError as http_err:
#        print(f"HTTP error occurred: {http_err}")
        logging.error(http_err)
    except requests.exceptions.RequestException as req_err:
#        print(f"Request error occurred: {req_err}")
        logging.error(req_err)
    except requests.exceptions.Timeout:
#        print("The request timed out")
        logging.error('The request timed out')
    except requests.exceptions.ConnectionError as conn_err:
#        print("A connection error occurred")
        logging.error(conn_err)

def get_index(html_content: str):
    
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        nifty = soup.find('span', id='nifty_block_cp')
        sensex = soup.find('span', id='sensex_block_cp')

        table = soup.find('div', id ='keymactb1')
        commodities = table.find_all('b')
        gold = commodities[0].text
        silver = commodities[1].text
    
        table = soup.find_all('div', class_='bxcom')
        currencies = table[1].find_all('b')
        usd = currencies[0].text
    except AttributeError as attr_err:
#        print(f"Parsing error: {attr_err}")
        logging.error(f"Parsing error: {attr_err}" )
        return

    indices["nifty"] = nifty.text
    indices["sensex"] = sensex.text
    indices["gold"] = gold
    indices["silver"] = silver
    indices["usd"] = usd
    return

def get_tokens(html_content: str):
    try:
        soup = BeautifulSoup(html_content, 'html.parser')        
        table = soup.find('table', class_='sc-db1da501-3')
        paras_spans = table.find_all(['p','span'])
    except AttributeError as attr_err:
#        print(f"Parsing error: {attr_err}")
        logging.error(f"Parsing error: {attr_err}" )
        return

    for indx, tags in enumerate(paras_spans):
        if (tags.text == 'BTC'):
            tokens["btc"] = paras_spans[indx+1].text
        if (tags.text == 'ETH'):
            tokens["eth"] = paras_spans[indx+1].text
        if (tags.text == 'SOL'):
            tokens["sol"] = paras_spans[indx+1].text
        if (tags.text == 'DOGE'):
            tokens["doge"] = paras_spans[indx+1].text
        if (tags.text == 'ADA'):
            tokens["ada"] = paras_spans[indx+1].text
    return

def main():

    logging.basicConfig(filename='indices.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

#    print('Started webscraping')
    dt = datetime.now()
    logging.info('Started webscraping')

    html_content = get_webpage('https://www.moneycontrol.com') 
    get_index(html_content)
        
    html_content = get_webpage('https://coinmarketcap.com/') 
    get_tokens(html_content)
    
    html_content = get_webpage('https://coinmarketcap.com/currencies/energy-web-token/') 
    soup = BeautifulSoup(html_content, 'html.parser')
    ewt = soup.find('span', class_='WXGwg')

    html_content = get_webpage('https://www.forbes.com/digital-assets/assets/solarcoin-slr/') 
    soup = BeautifulSoup(html_content, 'html.parser')
    slr = soup.find('span', class_='header-rank')

    with open('indices_v3.csv', 'a', newline='') as csvfile:
        csvwriter = csv.writer(csvfile)
        csvwriter.writerow([dt.strftime("%Y-%m-%d %H:%M"), indices["nifty"], indices["sensex"], indices["gold"], indices["silver"], indices["usd"],
                            tokens["btc"], tokens["eth"],  tokens["sol"], tokens["doge"], tokens["ada"], ewt.text, slr.text]
                            )

    logging.info('Completed webscraping')

if __name__== "__main__":
   main()

