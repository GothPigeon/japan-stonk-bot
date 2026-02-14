import discord
from discord import app_commands
from discord.ext import commands, tasks
import sqlite3
import asyncio
import random
from datetime import datetime, timedelta
import aiohttp
from typing import Optional, List, Tuple
import json
import pytz
import os

# Bot configuration
INTENTS = discord.Intents.default()
INTENTS.message_content = True
INTENTS.members = True

bot = commands.Bot(command_prefix="!", intents=INTENTS)

# Game constants
STARTING_BALANCE = 10_000_000  # ¥10M
WEEKLY_INCOME = 250_000  # ¥250K
BOOSTER_MULTIPLIER = 2
COMMISSION_RATE = 0.002  # 0.2%
MARGIN_CALL_THRESHOLD = 1.5  # 150%
BLACKJACK_MIN_BET = 500

# Database file - uses persistent storage if available
import os
DATABASE_FILE = os.getenv("DATABASE_PATH", "japan_stock_bot.db")
# For Koyeb: set DATABASE_PATH=/app/data/japan_stock_bot.db
# For local: uses japan_stock_bot.db in current directory

# Development mode - set to True to use mock prices if API fails
DEV_MODE = False  # Set to True for testing without API access

# Stock price cache
stock_cache = {}
stock_cache_time = None
CACHE_DURATION = timedelta(hours=3)

# Famous Japanese racehorses (including Uma Musume characters)
FAMOUS_HORSES = [
    # Legendary racehorses
    "Deep Impact", "Vodka", "Almond Eye", "Symboli Rudolf", "T M Opera O",
    "El Condor Pasa", "Silence Suzuka", "Oguri Cap", "Narita Brian", "Special Week",
    "Gentildonna", "Orfevre", "Gold Ship", "Buena Vista", "Curren Black Hill",
    "Air Groove", "Admire Mars", "Contrail", "Daiwa Scarlet", "Lord Kanaloa",
    
    # Uma Musume characters (Season 1 & 2)
    "Tokai Teio", "Mejiro McQueen", "Twin Turbo", "Winning Ticket", "Super Creek",
    "Grass Wonder", "Mayano Top Gun", "Haru Urara", "Gold City", "Ikuno Dictus",
    "Matikanefukukitaru", "Tamamo Cross", "Nice Nature", "King Halo", "Seiun Sky",
    "Machikane Tannhauser", "Eishin Flash", "Mejiro Palmer", "Taiki Shuttle",
    "Agnes Tachyon", "Admire Vega", "Inari One", "Winning Ticket", "Narita Taishin",
    "Smart Falcon", "Mejiro Dober", "Agnes Digital", "Symboli Kris S", "Air Shakur",
    "Mejiro Ryan", "Hishi Amazon", "Sakura Chiyono O", "Sirius Symboli", "Matikanetannhauser",
    
    # Uma Musume (Season 3 & additional)
    "Kitasan Black", "Satono Diamond", "Duramen", "Copano Rickey", "Jungle Pocket",
    "Manhattan Cafe", "Yamanin Zephyr", "Sweep Tosho", "Ines Fujin", "Mejiro Bright",
    "Rice Shower", "Mihono Bourbon", "Narita Taishin", "Mejiro Ardan", "Yaeno Muteki",
    "Mejiro Ramonu", "Yukino Bijin", "Sakura Laurel", "Sakura Bakushin O", "Hokko Tarumae",
    "K S Miracle", "Wonder Acute", "Nakayama Festa", "Cheval Grand", "Aston Machan",
    "Zenno Rob Roy", "Gold Ship", "Meisho Doto", "Curren Chan", "Neo Universe",
    
    # Additional famous Japanese racehorses
    "Symboli Indy", "Stay Gold", "Zenno Rob Roy", "Company", "Screen Hero",
    "Kane Hekili", "Rulership", "Just A Way", "Maurice", "Kitasan Black",
    "Epiphaneia", "Duramente", "Rey de Oro", "Satono Crown", "Makahiki",
    "Soul Stirring", "Deirdre", "Lucky Lilac", "Loves Only You", "Gran Alegria",
    "Danon Premium", "Kiseki", "Wagnerian", "Fierement", "Do Deuce",
    "Equinox", "Sodashi", "Efforia", "Titleholder", "Stunning Rose"
]

# Horse race tiers with odds
HORSE_TIERS = {
    'favorite': {'multiplier': 1.8, 'emoji': '⭐'},
    'mid_tier': {'multiplier': 3.5, 'emoji': '🔵'},
    'longshot': {'multiplier': 8.0, 'emoji': '💎'}
}

# Tokyo Stock Exchange (TSE) trading hours (JST)
TSE_OPEN_HOUR = 9
TSE_OPEN_MINUTE = 0
TSE_LUNCH_START_HOUR = 11
TSE_LUNCH_START_MINUTE = 30
TSE_LUNCH_END_HOUR = 12
TSE_LUNCH_END_MINUTE = 30
TSE_CLOSE_HOUR = 15
TSE_CLOSE_MINUTE = 0

# TSE holidays for 2025-2026 (approximate - some may vary)
TSE_HOLIDAYS = [
    # 2025
    "2025-01-01", "2025-01-02", "2025-01-03",  # New Year
    "2025-01-13",  # Coming of Age Day
    "2025-02-11",  # National Foundation Day
    "2025-02-23",  # Emperor's Birthday
    "2025-02-24",  # Emperor's Birthday observed
    "2025-03-20",  # Vernal Equinox Day
    "2025-04-29",  # Showa Day
    "2025-05-03",  # Constitution Memorial Day
    "2025-05-04",  # Greenery Day
    "2025-05-05",  # Children's Day
    "2025-05-06",  # Children's Day observed
    "2025-07-21",  # Marine Day
    "2025-08-11",  # Mountain Day
    "2025-09-15",  # Respect for the Aged Day
    "2025-09-23",  # Autumnal Equinox Day
    "2025-10-13",  # Sports Day
    "2025-11-03",  # Culture Day
    "2025-11-23",  # Labor Thanksgiving Day
    "2025-11-24",  # Labor Thanksgiving Day observed
    "2025-12-31",  # Year-end holiday
    
    # 2026
    "2026-01-01", "2026-01-02", "2026-01-03",  # New Year
    "2026-01-12",  # Coming of Age Day
    "2026-02-11",  # National Foundation Day
    "2026-02-23",  # Emperor's Birthday
    "2026-03-20",  # Vernal Equinox Day
    "2026-04-29",  # Showa Day
    "2026-05-03",  # Constitution Memorial Day
    "2026-05-04",  # Greenery Day
    "2026-05-05",  # Children's Day
    "2026-05-06",  # Children's Day observed
    "2026-07-20",  # Marine Day
    "2026-08-11",  # Mountain Day
    "2026-09-21",  # Respect for the Aged Day
    "2026-09-22",  # Autumnal Equinox Day
    "2026-10-12",  # Sports Day
    "2026-11-03",  # Culture Day
    "2026-11-23",  # Labor Thanksgiving Day
    "2026-12-31",  # Year-end holiday
]


# Database setup
def init_db():
    """Initialize the SQLite database"""
    # Ensure directory exists for database file
    db_dir = os.path.dirname(DATABASE_FILE)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    
    # Users table - use TEXT for datetime fields
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        balance INTEGER DEFAULT 0,
        last_weekly TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Stock positions table
    c.execute('''CREATE TABLE IF NOT EXISTS stock_positions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        ticker TEXT,
        shares INTEGER,
        avg_price REAL,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    )''')
    
    # Short positions table
    c.execute('''CREATE TABLE IF NOT EXISTS short_positions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        ticker TEXT,
        shares INTEGER,
        avg_price REAL,
        collateral INTEGER,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    )''')
    
    conn.commit()
    conn.close()


def get_user(user_id: int) -> dict:
    """Get or create user data"""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row  # Access columns by name
    c = conn.cursor()
    
    c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = c.fetchone()
    
    if not user:
        now = datetime.now().isoformat()
        c.execute("INSERT INTO users (user_id, balance, last_weekly) VALUES (?, ?, ?)",
                  (user_id, STARTING_BALANCE, now))
        conn.commit()
        
        # Fetch the newly created user
        c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        user = c.fetchone()
    
    # Parse datetime strings
    last_weekly_str = user['last_weekly']
    created_at_str = user['created_at']
    
    result = {
        'user_id': user['user_id'],
        'balance': user['balance'],
        'last_weekly': datetime.fromisoformat(last_weekly_str) if isinstance(last_weekly_str, str) else last_weekly_str,
        'created_at': datetime.fromisoformat(created_at_str) if isinstance(created_at_str, str) else created_at_str
    }
    
    conn.close()
    return result


def update_balance(user_id: int, new_balance: int):
    """Update user balance"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    c.execute("UPDATE users SET balance = ? WHERE user_id = ?", (new_balance, user_id))
    conn.commit()
    conn.close()


def get_stock_positions(user_id: int) -> List[dict]:
    """Get all stock positions for a user"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    c.execute("SELECT ticker, shares, avg_price FROM stock_positions WHERE user_id = ?", (user_id,))
    positions = [{'ticker': row[0], 'shares': row[1], 'avg_price': row[2]} for row in c.fetchall()]
    conn.close()
    return positions


def get_short_positions(user_id: int) -> List[dict]:
    """Get all short positions for a user"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    c.execute("SELECT ticker, shares, avg_price, collateral FROM short_positions WHERE user_id = ?", (user_id,))
    positions = [{'ticker': row[0], 'shares': row[1], 'avg_price': row[2], 'collateral': row[3]} 
                 for row in c.fetchall()]
    conn.close()
    return positions


def add_stock_position(user_id: int, ticker: str, shares: int, price: float):
    """Add or update stock position"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    
    c.execute("SELECT shares, avg_price FROM stock_positions WHERE user_id = ? AND ticker = ?",
              (user_id, ticker))
    existing = c.fetchone()
    
    if existing:
        old_shares, old_avg = existing
        new_shares = old_shares + shares
        new_avg = ((old_shares * old_avg) + (shares * price)) / new_shares
        c.execute("UPDATE stock_positions SET shares = ?, avg_price = ? WHERE user_id = ? AND ticker = ?",
                  (new_shares, new_avg, user_id, ticker))
    else:
        c.execute("INSERT INTO stock_positions (user_id, ticker, shares, avg_price) VALUES (?, ?, ?, ?)",
                  (user_id, ticker, shares, price))
    
    conn.commit()
    conn.close()


def remove_stock_position(user_id: int, ticker: str, shares: int) -> bool:
    """Remove shares from position"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    
    c.execute("SELECT shares FROM stock_positions WHERE user_id = ? AND ticker = ?", (user_id, ticker))
    existing = c.fetchone()
    
    if not existing or existing[0] < shares:
        conn.close()
        return False
    
    new_shares = existing[0] - shares
    if new_shares == 0:
        c.execute("DELETE FROM stock_positions WHERE user_id = ? AND ticker = ?", (user_id, ticker))
    else:
        c.execute("UPDATE stock_positions SET shares = ? WHERE user_id = ? AND ticker = ?",
                  (new_shares, user_id, ticker))
    
    conn.commit()
    conn.close()
    return True


def add_short_position(user_id: int, ticker: str, shares: int, price: float, collateral: int):
    """Add or update short position"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    
    c.execute("SELECT shares, avg_price, collateral FROM short_positions WHERE user_id = ? AND ticker = ?",
              (user_id, ticker))
    existing = c.fetchone()
    
    if existing:
        old_shares, old_avg, old_collateral = existing
        new_shares = old_shares + shares
        new_avg = ((old_shares * old_avg) + (shares * price)) / new_shares
        new_collateral = old_collateral + collateral
        c.execute("UPDATE short_positions SET shares = ?, avg_price = ?, collateral = ? WHERE user_id = ? AND ticker = ?",
                  (new_shares, new_avg, new_collateral, user_id, ticker))
    else:
        c.execute("INSERT INTO short_positions (user_id, ticker, shares, avg_price, collateral) VALUES (?, ?, ?, ?, ?)",
                  (user_id, ticker, shares, price, collateral))
    
    conn.commit()
    conn.close()


def remove_short_position(user_id: int, ticker: str, shares: int) -> Tuple[bool, float, int]:
    """Remove shares from short position, return (success, avg_price, collateral_returned)"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    
    c.execute("SELECT shares, avg_price, collateral FROM short_positions WHERE user_id = ? AND ticker = ?",
              (user_id, ticker))
    existing = c.fetchone()
    
    if not existing or existing[0] < shares:
        conn.close()
        return False, 0, 0
    
    old_shares, avg_price, total_collateral = existing
    new_shares = old_shares - shares
    collateral_per_share = total_collateral / old_shares
    collateral_returned = int(collateral_per_share * shares)
    
    if new_shares == 0:
        c.execute("DELETE FROM short_positions WHERE user_id = ? AND ticker = ?", (user_id, ticker))
    else:
        new_collateral = total_collateral - collateral_returned
        c.execute("UPDATE short_positions SET shares = ?, collateral = ? WHERE user_id = ? AND ticker = ?",
                  (new_shares, new_collateral, user_id, ticker))
    
    conn.commit()
    conn.close()
    return True, avg_price, collateral_returned


async def fetch_stock_price(ticker: str) -> Optional[float]:
    """Fetch stock price from Yahoo Finance API"""
    global stock_cache, stock_cache_time
    
    # Check cache
    if stock_cache_time and datetime.now() - stock_cache_time < CACHE_DURATION:
        if ticker in stock_cache:
            return stock_cache[ticker]
    
    # Refresh cache if needed
    if not stock_cache_time or datetime.now() - stock_cache_time >= CACHE_DURATION:
        await refresh_stock_cache()
    
    # Check cache again after refresh
    if ticker in stock_cache:
        return stock_cache[ticker]
    
    # If ticker not in cache, try fetching it directly (on-demand)
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        async with aiohttp.ClientSession(headers=headers) as session:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    try:
                        price = data['chart']['result'][0]['meta']['regularMarketPrice']
                        # Cache this price for future use
                        stock_cache[ticker] = price
                        return price
                    except (KeyError, IndexError, TypeError):
                        # Try alternative price field
                        try:
                            price = data['chart']['result'][0]['meta']['previousClose']
                            stock_cache[ticker] = price
                            return price
                        except:
                            pass
    except Exception as e:
        print(f"Error fetching price for {ticker}: {e}")
    
    # Fallback to mock prices in dev mode or if API fails
    if DEV_MODE or len(stock_cache) == 0:
        # Generate consistent mock price based on ticker
        import hashlib
        hash_val = int(hashlib.md5(ticker.encode()).hexdigest(), 16)
        mock_price = 1000 + (hash_val % 10000)
        stock_cache[ticker] = float(mock_price)
        print(f"Using mock price for {ticker}: ¥{mock_price}")
        return float(mock_price)
    
    return None


async def refresh_stock_cache():
    """Refresh the stock price cache from Yahoo Finance"""
    global stock_cache, stock_cache_time
    
    # Top 50 TSE stocks
    tickers = [
        "7203.T", "6758.T", "9984.T", "6861.T", "8306.T", "9433.T", "6098.T", 
        "8035.T", "4063.T", "6902.T", "6501.T", "8316.T", "9432.T", "6367.T",
        "4502.T", "4568.T", "4503.T", "6954.T", "7974.T", "8058.T", "4519.T",
        "7267.T", "7741.T", "8031.T", "6752.T", "3382.T", "6506.T", "8001.T",
        "4151.T", "9202.T", "4452.T", "4704.T", "8802.T", "6301.T", "8015.T"
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        async with aiohttp.ClientSession(headers=headers) as session:
            for ticker in tickers:
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
                try:
                    async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                        if response.status == 200:
                            data = await response.json()
                            try:
                                price = data['chart']['result'][0]['meta']['regularMarketPrice']
                                stock_cache[ticker] = price
                            except (KeyError, IndexError):
                                # Try alternative price field
                                try:
                                    price = data['chart']['result'][0]['meta']['previousClose']
                                    stock_cache[ticker] = price
                                except:
                                    pass
                except Exception as e:
                    print(f"Error fetching {ticker}: {e}")
                    
                await asyncio.sleep(0.1)  # Rate limiting
        
        stock_cache_time = datetime.now()
        print(f"Stock cache refreshed: {len(stock_cache)} stocks loaded")
    except Exception as e:
        print(f"Error refreshing stock cache: {e}")


async def search_ticker(query: str) -> Optional[str]:
    """Search for ticker by company name or ticker code"""
    query = query.upper().strip()
    
    # Common company name mappings
    company_map = {
        "TOYOTA": "7203.T",
        "SONY": "6758.T",
        "SOFTBANK": "9984.T",
        "KEYENCE": "6861.T",
        "MITSUBISHI UFJ": "8306.T",
        "MUFG": "8306.T",
        "NTT": "9432.T",
        "KDDI": "9433.T",
        "RECRUIT": "6098.T",
        "TOKYO ELECTRON": "8035.T",
        "SHIN-ETSU": "4063.T",
        "MURATA": "6902.T",
        "DAIKIN": "6367.T",
        "TAKEDA": "4502.T",
        "ASTELLAS": "4503.T",
        "CHUGAI": "4519.T",
        "FANUC": "6954.T",
        "NINTENDO": "7974.T",
        "MITSUBISHI CORP": "8058.T",
        "HONDA": "7267.T",
        "HOYA": "7741.T",
        "SUMITOMO MITSUI": "8316.T",
        "SMFG": "8316.T",
        "PANASONIC": "6752.T",
        "SEVEN & I": "3382.T",
        "7-ELEVEN": "3382.T",
        "KOMATSU": "6301.T",
        "NISSAN": "7201.T",
        "MAZDA": "7261.T",
        "SUZUKI": "7269.T",
        "SUBARU": "7270.T",
        "BRIDGESTONE": "5108.T",
        "CANON": "7751.T",
        "NIKON": "7731.T",
        "OLYMPUS": "7733.T",
        "CASIO": "6952.T",
        "CITIZEN": "7762.T",
        "SEIKO": "8050.T",
        "YAMAHA": "7951.T",
        "KAWASAKI": "7012.T",
        "MITSUBISHI HEAVY": "7011.T",
        "HITACHI": "6501.T",
        "TOSHIBA": "6502.T",
        "NEC": "6701.T",
        "FUJITSU": "6702.T",
        "SHARP": "6753.T",
        "JR EAST": "9020.T",
        "JR CENTRAL": "9022.T",
        "JR WEST": "9021.T",
        "ANA": "9202.T",
        "JAL": "9201.T",
        "JAPAN AIRLINES": "9201.T",
        "NOMURA": "8604.T",
        "DAIWA": "8601.T",
        "MIZUHO": "8411.T",
        "ORIX": "8591.T",
        "UNIQLO": "9983.T",
        "FAST RETAILING": "9983.T",
        "RAKUTEN": "4755.T",
        "LINE": "3938.T",
        "YAHOO JAPAN": "4689.T",
        "CYBERAGENT": "4751.T",
        "SEGA": "6460.T",
        "CAPCOM": "9697.T",
        "KONAMI": "9766.T",
        "SQUARE ENIX": "9684.T",
        "BANDAI NAMCO": "7832.T",
        "SHISEIDO": "4911.T",
        "KAO": "4452.T",
        "ASAHI": "2502.T",
        "KIRIN": "2503.T",
        "SAPPORO": "2501.T",
        "SUNTORY": "2587.T",
        "AJINOMOTO": "2802.T",
        "NISSIN": "2897.T",
    }
    
    # Check if it's a company name
    if query in company_map:
        return company_map[query]
    
    # Check if it's a partial match
    for name, ticker in company_map.items():
        if query in name:
            return ticker
    
    # Check if it's already a ticker with .T
    if query.endswith(".T"):
        return query
    
    # Try adding .T to a number
    if query.replace(".", "").isdigit():
        return f"{query}.T" if "." not in query else query
    
    return None


def format_yen(amount: int) -> str:
    """Format yen amount with commas"""
    return f"¥{amount:,}"


def get_tokyo_time() -> datetime:
    """Get current time in Tokyo timezone"""
    tokyo_tz = pytz.timezone('Asia/Tokyo')
    return datetime.now(tokyo_tz)


def is_market_open() -> Tuple[bool, str]:
    """
    Check if Tokyo Stock Exchange is currently open.
    Returns (is_open, reason)
    """
    tokyo_time = get_tokyo_time()
    
    # Check if it's a weekend
    if tokyo_time.weekday() >= 5:  # Saturday = 5, Sunday = 6
        return False, "Weekend"
    
    # Check if it's a holiday
    date_str = tokyo_time.strftime("%Y-%m-%d")
    if date_str in TSE_HOLIDAYS:
        # Try to identify the holiday name
        holiday_names = {
            "01-01": "New Year's Day",
            "01-02": "New Year Holiday",
            "01-03": "New Year Holiday",
            "01-12": "Coming of Age Day",
            "01-13": "Coming of Age Day",
            "02-11": "National Foundation Day",
            "02-23": "Emperor's Birthday",
            "02-24": "Emperor's Birthday (Observed)",
            "03-20": "Vernal Equinox Day",
            "04-29": "Showa Day",
            "05-03": "Constitution Memorial Day",
            "05-04": "Greenery Day",
            "05-05": "Children's Day",
            "05-06": "Children's Day (Observed)",
            "07-20": "Marine Day",
            "07-21": "Marine Day",
            "08-11": "Mountain Day",
            "09-15": "Respect for the Aged Day",
            "09-21": "Respect for the Aged Day",
            "09-22": "Autumnal Equinox Day",
            "09-23": "Autumnal Equinox Day",
            "10-12": "Sports Day",
            "10-13": "Sports Day",
            "11-03": "Culture Day",
            "11-23": "Labor Thanksgiving Day",
            "11-24": "Labor Thanksgiving Day (Observed)",
            "12-31": "New Year's Eve"
        }
        
        month_day = tokyo_time.strftime("%m-%d")
        holiday_name = holiday_names.get(month_day, "Public Holiday")
        return False, holiday_name
    
    # Check if it's during trading hours
    current_time = tokyo_time.time()
    morning_open = tokyo_time.replace(hour=TSE_OPEN_HOUR, minute=TSE_OPEN_MINUTE).time()
    lunch_start = tokyo_time.replace(hour=TSE_LUNCH_START_HOUR, minute=TSE_LUNCH_START_MINUTE).time()
    lunch_end = tokyo_time.replace(hour=TSE_LUNCH_END_HOUR, minute=TSE_LUNCH_END_MINUTE).time()
    close_time = tokyo_time.replace(hour=TSE_CLOSE_HOUR, minute=TSE_CLOSE_MINUTE).time()
    
    # Before market opens
    if current_time < morning_open:
        return False, "Pre-market (Opens at 9:00 AM JST)"
    
    # Lunch break
    if lunch_start <= current_time < lunch_end:
        return False, "Lunch Break (Reopens at 12:30 PM JST)"
    
    # After market closes
    if current_time >= close_time:
        return False, "After-hours (Closed at 3:00 PM JST)"
    
    # Market is open!
    return True, "Open"


@bot.event
async def on_ready():
    """Bot startup"""
    print(f'Logged in as {bot.user}')
    init_db()
    await refresh_stock_cache()
    weekly_payout.start()
    check_margin_calls.start()
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(f"Failed to sync commands: {e}")


@tasks.loop(hours=1)
async def weekly_payout():
    """Automatic weekly payout task"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    
    now = datetime.now()
    now_str = now.isoformat()
    c.execute("SELECT user_id, last_weekly FROM users")
    users = c.fetchall()
    
    for user_id, last_weekly_str in users:
        if not last_weekly_str:
            continue
            
        # Parse the datetime string
        last_weekly = datetime.fromisoformat(last_weekly_str) if isinstance(last_weekly_str, str) else last_weekly_str
        
        if now - last_weekly >= timedelta(days=7):
            # Check if user is a booster
            try:
                guild = bot.guilds[0]  # Assumes single server
                member = guild.get_member(user_id)
                is_booster = member and member.premium_since is not None
            except:
                is_booster = False
            
            payout = WEEKLY_INCOME * (BOOSTER_MULTIPLIER if is_booster else 1)
            c.execute("UPDATE users SET balance = balance + ?, last_weekly = ? WHERE user_id = ?",
                      (payout, now_str, user_id))
    
    conn.commit()
    conn.close()


@tasks.loop(hours=1)
async def check_margin_calls():
    """Check for margin calls on short positions"""
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    
    c.execute("SELECT user_id, ticker, shares, avg_price, collateral FROM short_positions")
    positions = c.fetchall()
    
    for user_id, ticker, shares, avg_price, collateral in positions:
        current_price = await fetch_stock_price(ticker)
        if not current_price:
            continue
        
        # Calculate margin ratio
        position_value = shares * current_price
        initial_value = shares * avg_price
        loss = position_value - initial_value
        margin_ratio = (collateral - loss) / position_value if position_value > 0 else 0
        
        # Margin call if below threshold
        if margin_ratio < (1 / MARGIN_CALL_THRESHOLD):
            # Liquidate position
            buy_cost = int(shares * current_price)
            commission = int(buy_cost * COMMISSION_RATE)
            total_cost = buy_cost + commission
            
            # Remove position
            c.execute("DELETE FROM short_positions WHERE user_id = ? AND ticker = ?", (user_id, ticker))
            
            # Deduct from collateral
            remaining = collateral - total_cost
            c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (remaining, user_id))
            
            # Notify user
            try:
                user = await bot.fetch_user(user_id)
                embed = discord.Embed(
                    title="⚠️ MARGIN CALL - Position Liquidated",
                    description=f"Your short position on {ticker} was automatically closed due to margin requirements.",
                    color=discord.Color.red()
                )
                embed.add_field(name="Shares", value=f"{shares:,}", inline=True)
                embed.add_field(name="Closed At", value=format_yen(int(current_price)), inline=True)
                embed.add_field(name="Loss", value=format_yen(int(loss)), inline=False)
                embed.add_field(name="Remaining Collateral", value=format_yen(remaining), inline=False)
                await user.send(embed=embed)
            except:
                pass
    
    conn.commit()
    conn.close()


@bot.tree.command(name="market", description="Check Tokyo Stock Exchange status and current time")
async def market(interaction: discord.Interaction):
    """Check if the market is open"""
    tokyo_time = get_tokyo_time()
    is_open, reason = is_market_open()
    
    # Format time
    time_str = tokyo_time.strftime("%A, %B %d, %Y")
    time_clock = tokyo_time.strftime("%I:%M:%S %p JST")
    
    # Create embed
    if is_open:
        embed = discord.Embed(
            title="🟢 Tokyo Stock Exchange - OPEN",
            description=f"**{time_str}**\n{time_clock}",
            color=discord.Color.green()
        )
        embed.add_field(
            name="Market Status",
            value="✅ Trading is active",
            inline=False
        )
        embed.add_field(
            name="Trading Hours",
            value="Morning: 9:00 AM - 11:30 AM JST\nAfternoon: 12:30 PM - 3:00 PM JST",
            inline=False
        )
    else:
        # Determine color based on reason
        if "Holiday" in reason or "Weekend" in reason:
            color = discord.Color.red()
            emoji = "🔴"
        else:
            color = discord.Color.orange()
            emoji = "🟡"
        
        embed = discord.Embed(
            title=f"{emoji} Tokyo Stock Exchange - CLOSED",
            description=f"**{time_str}**\n{time_clock}",
            color=color
        )
        embed.add_field(
            name="Market Status",
            value=f"❌ {reason}",
            inline=False
        )
        embed.add_field(
            name="Trading Hours",
            value="Morning: 9:00 AM - 11:30 AM JST\nAfternoon: 12:30 PM - 3:00 PM JST\n(Mon-Fri, excluding holidays)",
            inline=False
        )
    
    # Add note about bot trading
    embed.set_footer(text="Note: You can still trade in this bot even when the real market is closed!")
    
    await interaction.response.send_message(embed=embed)


# ===== STOCK COMMANDS =====

@bot.tree.command(name="balance", description="Check your yen balance")
async def balance(interaction: discord.Interaction):
    """Check user balance"""
    user = get_user(interaction.user.id)
    
    embed = discord.Embed(
        title="💴 Your Balance",
        description=f"**{format_yen(user['balance'])}**",
        color=discord.Color.gold()
    )
    
    # Check next weekly payout
    now = datetime.now()
    time_since_last = now - user['last_weekly']
    time_until_next = timedelta(days=7) - time_since_last
    
    days = time_until_next.days
    hours = time_until_next.seconds // 3600
    
    # Check if user is booster
    member = interaction.guild.get_member(interaction.user.id)
    is_booster = member and member.premium_since is not None
    payout = WEEKLY_INCOME * (BOOSTER_MULTIPLIER if is_booster else 1)
    
    embed.add_field(
        name="Next Weekly Payout",
        value=f"{format_yen(payout)} in {days}d {hours}h",
        inline=False
    )
    
    if is_booster:
        embed.set_footer(text="⭐ Server Booster - 2x weekly income!")
    
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="networth", description="View your total net worth and positions")
async def networth(interaction: discord.Interaction):
    """Display user's net worth breakdown"""
    await interaction.response.defer()
    
    user = get_user(interaction.user.id)
    stock_positions = get_stock_positions(interaction.user.id)
    short_positions = get_short_positions(interaction.user.id)
    
    # Calculate stock value
    stock_value = 0
    stock_details = []
    for pos in stock_positions:
        price = await fetch_stock_price(pos['ticker'])
        if price:
            value = int(pos['shares'] * price)
            stock_value += value
            profit = value - int(pos['shares'] * pos['avg_price'])
            stock_details.append(
                f"**{pos['ticker']}**: {pos['shares']:,} shares @ {format_yen(int(price))} "
                f"= {format_yen(value)} ({'+' if profit >= 0 else ''}{format_yen(profit)})"
            )
    
    # Calculate short P&L
    short_pnl = 0
    short_details = []
    for pos in short_positions:
        price = await fetch_stock_price(pos['ticker'])
        if price:
            current_value = int(pos['shares'] * price)
            initial_value = int(pos['shares'] * pos['avg_price'])
            pnl = initial_value - current_value
            short_pnl += pnl
            short_details.append(
                f"**{pos['ticker']}**: {pos['shares']:,} shares shorted @ {format_yen(int(pos['avg_price']))} "
                f"| Current: {format_yen(int(price))} | P&L: {'+' if pnl >= 0 else ''}{format_yen(pnl)}"
            )
    
    total_networth = user['balance'] + stock_value + short_pnl
    
    embed = discord.Embed(
        title="📊 Net Worth Breakdown",
        color=discord.Color.green() if total_networth >= STARTING_BALANCE else discord.Color.red()
    )
    
    embed.add_field(name="💴 Cash Balance", value=format_yen(user['balance']), inline=True)
    embed.add_field(name="📈 Stock Value", value=format_yen(stock_value), inline=True)
    embed.add_field(name="📉 Short P&L", value=format_yen(short_pnl), inline=True)
    embed.add_field(name="💰 Total Net Worth", value=f"**{format_yen(total_networth)}**", inline=False)
    
    if stock_details:
        embed.add_field(name="Stock Positions", value="\n".join(stock_details), inline=False)
    
    if short_details:
        embed.add_field(name="Short Positions", value="\n".join(short_details), inline=False)
    
    profit = total_networth - STARTING_BALANCE
    embed.set_footer(text=f"All-time P&L: {'+' if profit >= 0 else ''}{format_yen(profit)}")
    
    await interaction.followup.send(embed=embed)


@bot.tree.command(name="stock", description="Stock trading commands")
@app_commands.describe(
    action="Buy, sell, short, or close short position",
    ticker="Stock ticker code (e.g., 7203.T) or company name (e.g., Toyota)",
    shares="Number of shares"
)
@app_commands.choices(action=[
    app_commands.Choice(name="Buy", value="buy"),
    app_commands.Choice(name="Sell", value="sell"),
    app_commands.Choice(name="Short", value="short"),
    app_commands.Choice(name="Close Short", value="close_short"),
    app_commands.Choice(name="Price Check", value="price")
])
async def stock(interaction: discord.Interaction, action: str, ticker: str, shares: int = 0):
    """Stock trading command"""
    await interaction.response.defer()
    
    # Search for ticker
    resolved_ticker = await search_ticker(ticker)
    if not resolved_ticker:
        await interaction.followup.send(f"❌ Could not find ticker for '{ticker}'. Try using the full ticker code (e.g., 7203.T)")
        return
    
    # Get price
    price = await fetch_stock_price(resolved_ticker)
    if not price:
        await interaction.followup.send(
            f"❌ Could not fetch price for **{resolved_ticker}**.\n\n"
            f"This could mean:\n"
            f"• The ticker doesn't exist on Tokyo Stock Exchange\n"
            f"• Yahoo Finance doesn't have data for this ticker\n"
            f"• The ticker format is incorrect (should be XXXX.T)\n\n"
            f"**Supported stocks**: Use `/market` to see trading status, or try major stocks like:\n"
            f"7203.T (Toyota), 6758.T (Sony), 9984.T (Softbank), 8306.T (MUFG), 9433.T (KDDI)"
        )
        return
    
    # Price check only
    if action == "price":
        embed = discord.Embed(
            title=f"📊 {resolved_ticker}",
            description=f"Current Price: **{format_yen(int(price))}**",
            color=discord.Color.blue()
        )
        await interaction.followup.send(embed=embed)
        return
    
    if shares <= 0:
        await interaction.followup.send("❌ Please specify a valid number of shares")
        return
    
    user = get_user(interaction.user.id)
    
    # BUY
    if action == "buy":
        cost = int(shares * price)
        commission = int(cost * COMMISSION_RATE)
        total_cost = cost + commission
        
        if user['balance'] < total_cost:
            await interaction.followup.send(f"❌ Insufficient funds. Need {format_yen(total_cost)}, have {format_yen(user['balance'])}")
            return
        
        # Confirm
        embed = discord.Embed(
            title="🛒 Confirm Purchase",
            color=discord.Color.green()
        )
        embed.add_field(name="Stock", value=resolved_ticker, inline=True)
        embed.add_field(name="Shares", value=f"{shares:,}", inline=True)
        embed.add_field(name="Price per Share", value=format_yen(int(price)), inline=True)
        embed.add_field(name="Subtotal", value=format_yen(cost), inline=True)
        embed.add_field(name="Commission (0.2%)", value=format_yen(commission), inline=True)
        embed.add_field(name="Total Cost", value=f"**{format_yen(total_cost)}**", inline=True)
        
        view = ConfirmView()
        await interaction.followup.send(embed=embed, view=view)
        await view.wait()
        
        if view.value:
            add_stock_position(interaction.user.id, resolved_ticker, shares, price)
            update_balance(interaction.user.id, user['balance'] - total_cost)
            await interaction.followup.send(f"✅ Purchased {shares:,} shares of {resolved_ticker} for {format_yen(total_cost)}")
        else:
            await interaction.followup.send("❌ Purchase cancelled")
    
    # SELL
    elif action == "sell":
        positions = get_stock_positions(interaction.user.id)
        position = next((p for p in positions if p['ticker'] == resolved_ticker), None)
        
        if not position or position['shares'] < shares:
            await interaction.followup.send(f"❌ You don't have {shares:,} shares of {resolved_ticker} to sell")
            return
        
        revenue = int(shares * price)
        commission = int(revenue * COMMISSION_RATE)
        total_revenue = revenue - commission
        
        # Confirm
        embed = discord.Embed(
            title="💰 Confirm Sale",
            color=discord.Color.green()
        )
        embed.add_field(name="Stock", value=resolved_ticker, inline=True)
        embed.add_field(name="Shares", value=f"{shares:,}", inline=True)
        embed.add_field(name="Price per Share", value=format_yen(int(price)), inline=True)
        embed.add_field(name="Subtotal", value=format_yen(revenue), inline=True)
        embed.add_field(name="Commission (0.2%)", value=format_yen(commission), inline=True)
        embed.add_field(name="Total Revenue", value=f"**{format_yen(total_revenue)}**", inline=True)
        
        profit = int(shares * (price - position['avg_price'])) - commission
        embed.add_field(name="Profit/Loss", value=f"**{'+' if profit >= 0 else ''}{format_yen(profit)}**", inline=False)
        
        view = ConfirmView()
        await interaction.followup.send(embed=embed, view=view)
        await view.wait()
        
        if view.value:
            remove_stock_position(interaction.user.id, resolved_ticker, shares)
            update_balance(interaction.user.id, user['balance'] + total_revenue)
            await interaction.followup.send(f"✅ Sold {shares:,} shares of {resolved_ticker} for {format_yen(total_revenue)} ({'+' if profit >= 0 else ''}{format_yen(profit)})")
        else:
            await interaction.followup.send("❌ Sale cancelled")
    
    # SHORT
    elif action == "short":
        value = int(shares * price)
        commission = int(value * COMMISSION_RATE)
        required_collateral = int(value * 1.5)  # 150% margin requirement
        total_required = required_collateral + commission
        
        if user['balance'] < total_required:
            await interaction.followup.send(f"❌ Insufficient funds for collateral. Need {format_yen(total_required)}, have {format_yen(user['balance'])}")
            return
        
        # Confirm
        embed = discord.Embed(
            title="📉 Confirm Short Position",
            color=discord.Color.orange()
        )
        embed.add_field(name="Stock", value=resolved_ticker, inline=True)
        embed.add_field(name="Shares", value=f"{shares:,}", inline=True)
        embed.add_field(name="Short Price", value=format_yen(int(price)), inline=True)
        embed.add_field(name="Position Value", value=format_yen(value), inline=True)
        embed.add_field(name="Required Collateral (150%)", value=format_yen(required_collateral), inline=True)
        embed.add_field(name="Commission (0.2%)", value=format_yen(commission), inline=True)
        embed.add_field(name="Total Required", value=f"**{format_yen(total_required)}**", inline=False)
        embed.set_footer(text="⚠️ Warning: Unlimited risk if price rises. Margin call at 150% ratio.")
        
        view = ConfirmView()
        await interaction.followup.send(embed=embed, view=view)
        await view.wait()
        
        if view.value:
            add_short_position(interaction.user.id, resolved_ticker, shares, price, required_collateral)
            update_balance(interaction.user.id, user['balance'] - total_required)
            await interaction.followup.send(f"✅ Opened short position: {shares:,} shares of {resolved_ticker} @ {format_yen(int(price))}")
        else:
            await interaction.followup.send("❌ Short cancelled")
    
    # CLOSE SHORT
    elif action == "close_short":
        short_positions = get_short_positions(interaction.user.id)
        position = next((p for p in short_positions if p['ticker'] == resolved_ticker), None)
        
        if not position or position['shares'] < shares:
            await interaction.followup.send(f"❌ You don't have {shares:,} shares shorted for {resolved_ticker}")
            return
        
        buy_cost = int(shares * price)
        commission = int(buy_cost * COMMISSION_RATE)
        total_cost = buy_cost + commission
        
        success, avg_price, collateral_returned = remove_short_position(interaction.user.id, resolved_ticker, shares)
        if not success:
            await interaction.followup.send("❌ Error closing position")
            return
        
        initial_value = int(shares * avg_price)
        profit = initial_value - buy_cost - commission
        net_return = collateral_returned + profit
        
        # Confirm
        embed = discord.Embed(
            title="🔒 Confirm Close Short",
            color=discord.Color.green() if profit >= 0 else discord.Color.red()
        )
        embed.add_field(name="Stock", value=resolved_ticker, inline=True)
        embed.add_field(name="Shares", value=f"{shares:,}", inline=True)
        embed.add_field(name="Close Price", value=format_yen(int(price)), inline=True)
        embed.add_field(name="Shorted At", value=format_yen(int(avg_price)), inline=True)
        embed.add_field(name="Buy Cost", value=format_yen(buy_cost), inline=True)
        embed.add_field(name="Commission (0.2%)", value=format_yen(commission), inline=True)
        embed.add_field(name="Profit/Loss", value=f"**{'+' if profit >= 0 else ''}{format_yen(profit)}**", inline=True)
        embed.add_field(name="Collateral Returned", value=format_yen(collateral_returned), inline=True)
        embed.add_field(name="Net Return", value=f"**{format_yen(net_return)}**", inline=True)
        
        view = ConfirmView()
        await interaction.followup.send(embed=embed, view=view)
        await view.wait()
        
        if view.value:
            # Already removed from database, just update balance
            update_balance(interaction.user.id, user['balance'] + net_return)
            await interaction.followup.send(f"✅ Closed short position: {shares:,} shares of {resolved_ticker} ({'+' if profit >= 0 else ''}{format_yen(profit)})")
        else:
            # Re-add the position
            add_short_position(interaction.user.id, resolved_ticker, shares, avg_price, collateral_returned)
            await interaction.followup.send("❌ Close cancelled")


# ===== GAMBLING COMMANDS =====

@bot.tree.command(name="gamble", description="Gambling games")
@app_commands.describe(
    game="Choose a game",
    amount="Bet amount in yen"
)
@app_commands.choices(game=[
    app_commands.Choice(name="Blackjack", value="blackjack"),
    app_commands.Choice(name="Horse Racing", value="horse"),
    app_commands.Choice(name="Cho-Han (Dice)", value="chohan")
])
async def gamble(interaction: discord.Interaction, game: str, amount: int):
    """Gambling command"""
    user = get_user(interaction.user.id)
    
    if amount <= 0:
        await interaction.response.send_message("❌ Bet amount must be positive")
        return
    
    if user['balance'] < amount:
        await interaction.response.send_message(f"❌ Insufficient funds. You have {format_yen(user['balance'])}")
        return
    
    if game == "blackjack":
        if amount < BLACKJACK_MIN_BET:
            await interaction.response.send_message(f"❌ Minimum bet is {format_yen(BLACKJACK_MIN_BET)}")
            return
        await play_blackjack(interaction, amount)
    
    elif game == "horse":
        await play_horse_race(interaction, amount)
    
    elif game == "chohan":
        await play_chohan(interaction, amount)


async def play_blackjack(interaction: discord.Interaction, bet: int):
    """Blackjack game"""
    deck = create_deck()
    random.shuffle(deck)
    
    player_hand = [deck.pop(), deck.pop()]
    dealer_hand = [deck.pop(), deck.pop()]
    
    user = get_user(interaction.user.id)
    
    embed = discord.Embed(
        title="🎴 Blackjack",
        description=f"Bet: {format_yen(bet)}",
        color=discord.Color.blue()
    )
    
    player_value = calculate_hand_value(player_hand)
    dealer_show = dealer_hand[0]
    
    embed.add_field(name="Your Hand", value=f"{' '.join(player_hand)} = **{player_value}**", inline=False)
    embed.add_field(name="Dealer Shows", value=f"{dealer_show} = {card_value(dealer_show)}", inline=False)
    
    # Check for blackjack
    if player_value == 21:
        embed.add_field(name="Result", value="🎉 BLACKJACK! You win 1.5x!", inline=False)
        winnings = int(bet * 1.5)
        update_balance(interaction.user.id, user['balance'] + winnings)
        embed.set_footer(text=f"Won {format_yen(winnings)} | New balance: {format_yen(user['balance'] + winnings)}")
        await interaction.response.send_message(embed=embed)
        return
    
    view = BlackjackView(deck, player_hand, dealer_hand, bet, interaction.user.id)
    await interaction.response.send_message(embed=embed, view=view)


async def play_horse_race(interaction: discord.Interaction, bet: int):
    """Horse racing game"""
    # Select 6 horses
    horses = random.sample(FAMOUS_HORSES, 6)
    
    # Assign tiers
    horse_data = []
    tiers = ['favorite'] + ['mid_tier'] * 3 + ['longshot'] * 2
    random.shuffle(tiers)
    
    for i, horse in enumerate(horses):
        tier = tiers[i]
        horse_data.append({
            'name': horse,
            'tier': tier,
            'multiplier': HORSE_TIERS[tier]['multiplier'],
            'emoji': HORSE_TIERS[tier]['emoji'],
            'position': 0
        })
    
    # Show betting options
    embed = discord.Embed(
        title="🏇 Horse Racing - Place Your Bet",
        description=f"Bet Amount: {format_yen(bet)}",
        color=discord.Color.blue()
    )
    
    for i, h in enumerate(horse_data, 1):
        embed.add_field(
            name=f"{i}. {h['emoji']} {h['name']}",
            value=f"Odds: {h['multiplier']}x",
            inline=True
        )
    
    view = HorseRaceView(horse_data, bet, interaction.user.id)
    await interaction.response.send_message(embed=embed, view=view)


async def play_chohan(interaction: discord.Interaction, bet: int):
    """Cho-Han dice game"""
    embed = discord.Embed(
        title="🎲 Cho-Han (丁半)",
        description=f"Bet Amount: {format_yen(bet)}\n\nWill the dice sum be **Even (Cho)** or **Odd (Han)**?",
        color=discord.Color.blue()
    )
    
    view = ChoHanView(bet, interaction.user.id)
    await interaction.response.send_message(embed=embed, view=view)


# ===== HELPER FUNCTIONS =====

def create_deck():
    """Create a deck of cards"""
    suits = ['♠', '♥', '♦', '♣']
    ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
    return [f"{rank}{suit}" for suit in suits for rank in ranks]


def card_value(card):
    """Get card value"""
    rank = card[:-1]
    if rank in ['J', 'Q', 'K']:
        return 10
    elif rank == 'A':
        return 11
    return int(rank)


def calculate_hand_value(hand):
    """Calculate hand value with aces"""
    value = sum(card_value(card) for card in hand)
    aces = sum(1 for card in hand if card.startswith('A'))
    
    while value > 21 and aces > 0:
        value -= 10
        aces -= 1
    
    return value


# ===== DISCORD VIEWS =====

class ConfirmView(discord.ui.View):
    """Confirmation view"""
    def __init__(self):
        super().__init__(timeout=30)
        self.value = None
    
    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.green)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.value = True
        self.stop()
        await interaction.response.defer()
    
    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.red)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.value = False
        self.stop()
        await interaction.response.defer()


class BlackjackView(discord.ui.View):
    """Blackjack game view"""
    def __init__(self, deck, player_hand, dealer_hand, bet, user_id):
        super().__init__(timeout=60)
        self.deck = deck
        self.player_hand = player_hand
        self.dealer_hand = dealer_hand
        self.bet = bet
        self.user_id = user_id
    
    @discord.ui.button(label="Hit", style=discord.ButtonStyle.primary)
    async def hit(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ This isn't your game!", ephemeral=True)
            return
        
        self.player_hand.append(self.deck.pop())
        player_value = calculate_hand_value(self.player_hand)
        
        embed = discord.Embed(title="🎴 Blackjack", color=discord.Color.blue())
        embed.add_field(name="Your Hand", value=f"{' '.join(self.player_hand)} = **{player_value}**", inline=False)
        embed.add_field(name="Dealer Shows", value=f"{self.dealer_hand[0]}", inline=False)
        
        if player_value > 21:
            user = get_user(self.user_id)
            update_balance(self.user_id, user['balance'] - self.bet)
            embed.add_field(name="Result", value="💥 BUST! You lose.", inline=False)
            embed.set_footer(text=f"Lost {format_yen(self.bet)} | New balance: {format_yen(user['balance'] - self.bet)}")
            await interaction.response.edit_message(embed=embed, view=None)
            self.stop()
        else:
            await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label="Stand", style=discord.ButtonStyle.success)
    async def stand(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ This isn't your game!", ephemeral=True)
            return
        
        # Dealer plays
        dealer_value = calculate_hand_value(self.dealer_hand)
        while dealer_value < 17:
            self.dealer_hand.append(self.deck.pop())
            dealer_value = calculate_hand_value(self.dealer_hand)
        
        player_value = calculate_hand_value(self.player_hand)
        
        embed = discord.Embed(title="🎴 Blackjack", color=discord.Color.blue())
        embed.add_field(name="Your Hand", value=f"{' '.join(self.player_hand)} = **{player_value}**", inline=False)
        embed.add_field(name="Dealer Hand", value=f"{' '.join(self.dealer_hand)} = **{dealer_value}**", inline=False)
        
        user = get_user(self.user_id)
        
        if dealer_value > 21:
            winnings = self.bet
            update_balance(self.user_id, user['balance'] + winnings)
            embed.add_field(name="Result", value="🎉 Dealer busts! You win!", inline=False)
            embed.set_footer(text=f"Won {format_yen(winnings)} | New balance: {format_yen(user['balance'] + winnings)}")
        elif player_value > dealer_value:
            winnings = self.bet
            update_balance(self.user_id, user['balance'] + winnings)
            embed.add_field(name="Result", value="🎉 You win!", inline=False)
            embed.set_footer(text=f"Won {format_yen(winnings)} | New balance: {format_yen(user['balance'] + winnings)}")
        elif player_value < dealer_value:
            update_balance(self.user_id, user['balance'] - self.bet)
            embed.add_field(name="Result", value="😔 Dealer wins.", inline=False)
            embed.set_footer(text=f"Lost {format_yen(self.bet)} | New balance: {format_yen(user['balance'] - self.bet)}")
        else:
            embed.add_field(name="Result", value="🤝 Push! Bet returned.", inline=False)
            embed.set_footer(text=f"Balance: {format_yen(user['balance'])}")
        
        await interaction.response.edit_message(embed=embed, view=None)
        self.stop()


class HorseRaceView(discord.ui.View):
    """Horse race betting view"""
    def __init__(self, horses, bet, user_id):
        super().__init__(timeout=60)
        self.horses = horses
        self.bet = bet
        self.user_id = user_id
        
        # Add buttons for each horse
        for i, horse in enumerate(horses):
            button = discord.ui.Button(
                label=f"{i+1}. {horse['name']}",
                style=discord.ButtonStyle.primary,
                custom_id=str(i)
            )
            button.callback = self.create_callback(i)
            self.add_item(button)
    
    def create_callback(self, horse_index):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("❌ This isn't your race!", ephemeral=True)
                return
            
            await self.run_race(interaction, horse_index)
        return callback
    
    async def run_race(self, interaction: discord.Interaction, selected_horse):
        """Run the race animation"""
        await interaction.response.defer()
        
        chosen = self.horses[selected_horse]
        
        # Race simulation
        track_length = 100
        for horse in self.horses:
            horse['position'] = 0
        
        messages = [
            "🏁 The gates open! The horses burst out of the starting gate!",
            "🏇 They're rounding the first turn! The pack is bunched together!",
            "💨 Into the backstretch! Some horses are making their move!",
            "🔥 Final turn! It's heating up as they head for home!",
            "⚡ Down the stretch they come! It's a thrilling finish!"
        ]
        
        for i, msg in enumerate(messages):
            # Update positions
            for horse in self.horses:
                if horse['tier'] == 'favorite':
                    speed = random.randint(18, 22)
                elif horse['tier'] == 'mid_tier':
                    speed = random.randint(16, 24)
                else:  # longshot
                    speed = random.randint(14, 26)
                horse['position'] += speed
            
            # Create position display
            sorted_horses = sorted(self.horses, key=lambda h: h['position'], reverse=True)
            position_text = "\n".join([
                f"{j+1}. {h['emoji']} {h['name']}: {'█' * (h['position'] // 5)}🏇"
                for j, h in enumerate(sorted_horses)
            ])
            
            embed = discord.Embed(
                title="🏇 Horse Race",
                description=f"{msg}\n\n{position_text}",
                color=discord.Color.blue()
            )
            embed.set_footer(text=f"Your bet: {chosen['name']} ({format_yen(self.bet)})")
            
            if i == 0:
                await interaction.followup.send(embed=embed)
            else:
                await interaction.edit_original_response(embed=embed)
            
            if i < len(messages) - 1:
                await asyncio.sleep(2)
        
        # Determine winner
        winner = max(self.horses, key=lambda h: h['position'])
        
        # Final result
        sorted_horses = sorted(self.horses, key=lambda h: h['position'], reverse=True)
        position_text = "\n".join([
            f"{j+1}. {h['emoji']} {h['name']}" + (" 🏆" if j == 0 else "")
            for j, h in enumerate(sorted_horses)
        ])
        
        user = get_user(self.user_id)
        
        embed = discord.Embed(title="🏁 Race Results", color=discord.Color.blue())
        embed.add_field(name="Final Standings", value=position_text, inline=False)
        
        if winner['name'] == chosen['name']:
            winnings = int(self.bet * chosen['multiplier'])
            update_balance(self.user_id, user['balance'] + winnings)
            embed.add_field(name="Result", value=f"🎉 **{chosen['name']} WINS!**", inline=False)
            embed.set_footer(text=f"Won {format_yen(winnings)} ({chosen['multiplier']}x) | New balance: {format_yen(user['balance'] + winnings)}")
            embed.color = discord.Color.gold()
        else:
            update_balance(self.user_id, user['balance'] - self.bet)
            embed.add_field(name="Result", value=f"😔 {chosen['name']} didn't win. {winner['name']} takes it!", inline=False)
            embed.set_footer(text=f"Lost {format_yen(self.bet)} | New balance: {format_yen(user['balance'] - self.bet)}")
            embed.color = discord.Color.red()
        
        await interaction.edit_original_response(embed=embed)
        self.stop()


class ChoHanView(discord.ui.View):
    """Cho-Han betting view"""
    def __init__(self, bet, user_id):
        super().__init__(timeout=60)
        self.bet = bet
        self.user_id = user_id
    
    @discord.ui.button(label="丁 Even (Cho)", style=discord.ButtonStyle.primary, emoji="🎲")
    async def cho(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ This isn't your game!", ephemeral=True)
            return
        await self.roll_dice(interaction, "even")
    
    @discord.ui.button(label="半 Odd (Han)", style=discord.ButtonStyle.primary, emoji="🎲")
    async def han(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ This isn't your game!", ephemeral=True)
            return
        await self.roll_dice(interaction, "odd")
    
    async def roll_dice(self, interaction: discord.Interaction, bet_type):
        """Roll the dice and determine outcome"""
        await interaction.response.defer()
        
        embed = discord.Embed(
            title="🎲 Cho-Han (丁半)",
            description=f"Bet: {format_yen(self.bet)} on **{'EVEN (Cho)' if bet_type == 'even' else 'ODD (Han)'}**\n\nThe dice are shaken... 🎲🎲",
            color=discord.Color.blue()
        )
        await interaction.followup.send(embed=embed)
        await asyncio.sleep(2)
        
        # Roll dice
        die1 = random.randint(1, 6)
        die2 = random.randint(1, 6)
        total = die1 + die2
        
        dice_emoji = {1: '⚀', 2: '⚁', 3: '⚂', 4: '⚃', 5: '⚄', 6: '⚅'}
        result_type = "even" if total % 2 == 0 else "odd"
        
        user = get_user(self.user_id)
        won = result_type == bet_type
        
        embed = discord.Embed(
            title="🎲 Cho-Han (丁半)",
            color=discord.Color.gold() if won else discord.Color.red()
        )
        embed.add_field(name="The cup is lifted!", value="\u200b", inline=False)
        embed.add_field(name="🎲 Die 1", value=f"{dice_emoji[die1]} ({die1})", inline=True)
        embed.add_field(name="🎲 Die 2", value=f"{dice_emoji[die2]} ({die2})", inline=True)
        embed.add_field(name="Total", value=f"**{total}**", inline=True)
        embed.add_field(
            name="Result",
            value=f"**{'EVEN (Cho) 丁' if result_type == 'even' else 'ODD (Han) 半'}** {'✅' if won else '❌'}",
            inline=False
        )
        
        if won:
            winnings = self.bet
            update_balance(self.user_id, user['balance'] + winnings)
            embed.set_footer(text=f"You win {format_yen(winnings)}! | New balance: {format_yen(user['balance'] + winnings)}")
        else:
            update_balance(self.user_id, user['balance'] - self.bet)
            embed.set_footer(text=f"You lose {format_yen(self.bet)}. | New balance: {format_yen(user['balance'] - self.bet)}")
        
        await interaction.edit_original_response(embed=embed)
        self.stop()


# Run bot
if __name__ == "__main__":
    import os
    TOKEN = os.getenv("DISCORD_BOT_TOKEN")
    if not TOKEN:
        print("Error: DISCORD_BOT_TOKEN not found in environment variables")
        exit(1)
    bot.run(TOKEN)
