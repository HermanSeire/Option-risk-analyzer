import yfinance as yf
from datetime import datetime as dt



def ask_user():
    while True:
        symbol = input('Ticker name: ')
        symbol = symbol.strip().upper()
        if symbol == '':
            print('Empty ticker, try again')
            continue
        else:
            break
    while True:
        period = input('Time period(6mo - 10y): ')
        period = period.strip().lower()
        if not period.endswith('mo') and not period.endswith('y'):
            print('Incorrect period format, use \'y\' for year and \'mo\'for month')
            continue
        if period.endswith('mo'):
            if not period[:-2].isdigit():
                print('Incorrect digit format, please use whole numbers')
                continue
            if int(period[:-2])<6 or int(period[:-2])>120:
                print('incorrect time range, please stay within 6mo - 10y')
                continue
            else:
                break
        if period.endswith('y'):
            if not period[:-1].isdigit():
                print('Incorrect digit format, please use whole numbers')
                continue
            if int(period[:-1])<=0 or int(period[:-1])>10:
                print('incorrect time range, please stay within 6mo - 10y')
                continue
            else:
                break
    while True:
        money = input('Capital: ')
        try:
            money = float(money)
        except ValueError:
            print('Incorrect value, please use digits')
            continue
        if money > 0:
            break
        elif money <= 0:
            print('Don\'t use negative numbers')
    return symbol, period, money
        
def download_prices(symbol, period):
    ticker = yf.Ticker(symbol)
    table = ticker.history(period=period)
    if table.empty:
        return None, None, None
    closes = table["Close"].dropna()
    prices = closes.tolist()
    dates = closes.index.strftime("%Y-%m-%d").tolist()
    options = list(ticker.options)
    return prices, dates, options

def choose_end_date(options):
    today = dt.now().strftime("%Y-%m-%d")
    available = []
    print('Available end dates:')
    for i in range(len(options)):
        if today < options[i]:
            available.append(options[i])
            print(options[i])
    while True:
        end_date = input('Preferred end date: ').strip()
        try:
            dt.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            print('Incorrect date format, please use YYYY-MM-DD format')
            continue
        if end_date not in available:
            print('Please choose an available end date')
            continue
        else:
            return end_date

def get_option(symbol, end_date, price):
    chain = yf.Ticker(symbol).option_chain(end_date)
    table = chain.calls
    distance = (table["strike"] - price).abs()
    row = table.loc[distance.idxmin()]
    strike = row['strike']
    if row['ask'] > 0:
        cost = row['lastPrice']
    else:
        cost = row['ask']
    return strike, cost
    



if __name__ == "__main__":
    symbol, period, money = ask_user()
    prices, dates, options = download_prices(symbol, period)
    if prices is None:
        print("No data found for", symbol)
    else:
        print(len(prices), "prices from", dates[0], "to", dates[-1])
        print("Latest price:", prices[-1])
        print("End dates:", options[:5])
    end_date = choose_end_date(options)
    strike, cost = get_option(symbol, end_date, prices[-1])
    print("Strike:", strike, "Cost:", cost)