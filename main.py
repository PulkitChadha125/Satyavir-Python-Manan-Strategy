import pandas as pd
import datetime  # full module
import json
import requests
import time
import traceback
import sys
import mt5_integration
from datetime import datetime, timedelta


def delete_file_contents(file_name):
    try:
        # Open the file in write mode, which truncates it (deletes contents)
        with open(file_name, 'w') as file:
            file.truncate(0)
        print(f"Contents of {file_name} have been deleted.")
    except FileNotFoundError:
        print(f"File {file_name} not found.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")

          

def write_to_order_logs(message):
    with open('OrderLog.txt', 'a') as file:  # Open the file in append mode
        file.write(message + '\n')



def get_user_settings():
    global result_dict, instrument_id_list, Equity_instrument_id_list, Future_instrument_id_list, FyerSymbolList
    from datetime import datetime
    import pandas as pd

    delete_file_contents("OrderLog.txt")

    try:
        csv_path = 'TradeSettings.csv'
        df = pd.read_csv(csv_path)
        df.columns = df.columns.str.strip()

        result_dict = {}
        FyerSymbolList = []

        for index, row in df.iterrows():
            try:
                # --- Read raw values from CSV (no forced casting as per your preference) ---
                Symbol     = str(row.get('Symbol', '')).strip()
                TradeDist = str(row.get('TradeDist', '')).strip()
                BuyLot = str(row.get('BuyLot', '')).strip()
                SellLot = str(row.get('SellLot', '')).strip()

                
                # --- Unique key (allows multiple rows per underlying) ---
                unique_key = f"{Symbol}_{TradeDist}_{BuyLot}_{SellLot}" #TradeDist,BuyLot,SellLot

                # --- Build symbol_dict (no extra casting for your fields) ---
                symbol_dict = {
                    "Symbol": Symbol,
                    "TradeDist": TradeDist,
                    "BuyLot": BuyLot,
                    "SellLot": SellLot,
                    "unique_key": unique_key,
                    
                }

             

            except Exception as row_e:
                print(f"[Row {index}] Skipped due to error: {row_e}")

        print("result_dict: ", result_dict)
        print("-" * 50)

    except Exception as e:
        print("Error happened in fetching symbol", str(e))




def main_strategy():
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=10)


        now = datetime.now()
        now_time = now.time()
        time.sleep(1)
        fetch_start = time.time()

        for unique_key, params in result_dict.items():
            # initialize loop-specific variables to avoid UnboundLocalError
            symbol_name = params["FyresSymbol"]
            TIMESTAMP = datetime.now()
            
          

            
    except Exception as e:
        print("Error in main strategy:", str(e))
        traceback.print_exc()



if __name__ == "__main__":
    mt5_integration.connect_mt5()

    get_user_settings()
    while True:
            now =   datetime.now()   
            print(f"\nStarting main strategy at {datetime.now()}")
            main_strategy()
            time.sleep(1)
         