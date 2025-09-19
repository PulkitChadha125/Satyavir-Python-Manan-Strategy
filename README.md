# Satyavir Python Manan Strategy

A comprehensive MetaTrader 5 (MT5) trading strategy implementation in Python with automated position management and CSV-based configuration.

## 🚀 Features

- **MT5 Integration**: Complete MetaTrader 5 API integration for trading operations
- **Automated Trading**: Market order placement and position management
- **CSV Configuration**: Easy strategy configuration via `TradeSettings.csv`
- **Position Management**: Open, monitor, and close positions programmatically
- **Error Handling**: Robust error handling with detailed logging
- **Real-time Data**: Live market data fetching and analysis

## 📋 Prerequisites

- **Windows OS** (MT5 requires Windows)
- **MetaTrader 5 Terminal** installed and logged in at least once
- **Python 3.7+** (64-bit recommended to match MT5)
- **MT5 Account** (Demo or Live)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone https://github.com/PulkitChadha125/Satyavir-Python-Manan-Strategy.git
cd Satyavir-Python-Manan-Strategy
```

### 2. Create Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## 📁 Project Structure

```
Satyavir-Python-Manan-Strategy/
├── main.py                 # Main trading strategy implementation
├── mt5_integration.py      # MT5 API integration module
├── TradeSettings.csv       # Trading configuration file
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── OrderLog.txt           # Trading logs (auto-generated)
└── .gitignore             # Git ignore file
```

## ⚙️ Configuration

### 1. MT5 Setup
1. Install MetaTrader 5 terminal
2. Login to your account (Demo or Live)
3. Ensure the terminal is running

### 2. Trading Settings
Edit `TradeSettings.csv` to configure your trading parameters:

```csv
Symbol,TradeDist,BuyLot,SellLot
XAUUSD,5,0.01,0.01
EURUSD,10,0.01,0.01
```

**Columns:**
- `Symbol`: Trading symbol (e.g., XAUUSD, EURUSD)
- `TradeDist`: Trading distance/range
- `BuyLot`: Buy order lot size
- `SellLot`: Sell order lot size

### 3. MT5 Login Configuration
Update the login credentials in `main.py`:

```python
# In main.py, update the login call
mt5_integration.login_to_mt5(login=YOUR_ACCOUNT_NUMBER, 
                           password="YOUR_PASSWORD", 
                           server="YOUR_SERVER")
```

## 🚀 Usage

### Basic Usage
```python
# Run the main strategy
python main.py
```

### Using MT5 Integration Functions
```python
from mt5_integration import *

# Connect to MT5
connect_mt5()

# Get market data
data = get_symbol_data("EURUSD")
print(f"EURUSD Bid: {data['bid']}, Ask: {data['ask']}")

# Place a market order
ticket = place_market_order(symbol="EURUSD", side="buy", volume=0.01)
print(f"Order placed with ticket: {ticket}")

# Get open positions
positions = get_open_positions()
for pos in positions:
    print(f"Position: {pos['symbol']} - Profit: {pos['profit']}")

# Close a position
result = close_order(ticket_id=123456789)
print(f"Close result: {result}")
```

## 📊 Available Functions

### MT5 Integration Functions

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `connect_mt5()` | Connect to MT5 terminal | None | bool |
| `get_symbol_data(symbol)` | Get market data for symbol | symbol: str | dict |
| `get_open_positions()` | Get all open positions | None | list |
| `get_position_details(ticket_id)` | Get specific position details | ticket_id: int | dict |
| `place_market_order(symbol, side, volume)` | Place market order | symbol, side, volume | int (ticket) |
| `close_order(ticket_id)` | Close position by ticket | ticket_id: int | dict |

### Main Strategy Functions

| Function | Description |
|----------|-------------|
| `get_user_settings()` | Load trading configuration from CSV |
| `main_strategy()` | Execute main trading strategy loop |
| `write_to_order_logs(message)` | Write to trading log file |
| `delete_file_contents(file_name)` | Clear log files |

## 📝 Logging

The system automatically logs trading activities to `OrderLog.txt`:
- Order placements
- Position updates
- Error messages
- Strategy execution details

## ⚠️ Important Notes

1. **Windows Only**: MT5 integration requires Windows OS
2. **64-bit Python**: Use 64-bit Python to match MT5 terminal
3. **Account Access**: Ensure MT5 terminal is logged in and accessible
4. **Risk Management**: Always test with demo accounts first
5. **Market Hours**: Strategy runs continuously - ensure market is open for live trading

## 🔧 Troubleshooting

### Common Issues

1. **"Failed to initialize MT5 API"**
   - Ensure MT5 terminal is installed and running
   - Check if antivirus is blocking MT5
   - Verify Python bitness matches MT5

2. **"Unsupported filling mode"**
   - Fixed automatically in the code
   - Function detects broker's supported filling modes

3. **"No open position found"**
   - Verify ticket ID exists
   - Check if position was already closed

4. **CSV Reading Errors**
   - Ensure `TradeSettings.csv` exists
   - Check CSV format and column names
   - Verify file permissions

## 📈 Strategy Overview

The trading strategy:
1. Loads configuration from `TradeSettings.csv`
2. Connects to MT5 terminal
3. Monitors configured symbols
4. Executes trading logic based on settings
5. Manages positions automatically
6. Logs all activities

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Pulkit Chadhas**
- GitHub: [@PulkitChadha125](https://github.com/PulkitChadha125)

## ⚠️ Disclaimer

This software is for educational and research purposes only. Trading involves substantial risk of loss and is not suitable for all investors. Past performance is not indicative of future results. Always test thoroughly with demo accounts before live trading.

## 📞 Support

For support and questions:
- Create an issue in this repository
- Check the troubleshooting section above
- Review MT5 documentation for API-specific questions

---

**Happy Trading! 📈**