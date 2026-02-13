# Japan Stock Market & Gambling Discord Bot

A Discord bot that simulates a Japan-themed stock market and gambling game where users can trade Tokyo Stock Exchange stocks, bet on simulated horse races, play blackjack, and play cho-han (traditional Japanese dice game).

## 📋 Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Configuration](#configuration)
- [Deployment to Railway.app](#deployment-to-railwayapp)
- [Commands](#commands)
- [Game Mechanics](#game-mechanics)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

### 💰 Currency System
- **Starting Balance**: ¥10,000,000 for all new users
- **Weekly Income**: ¥250,000 per week (automatic)
- **Server Booster Bonus**: 2x weekly income (¥500,000/week)
- **Bankruptcy Protection**: Users cannot go below ¥0

### 📈 Stock Trading
- **Real Tokyo Stock Exchange prices** (cached, updates every 3 hours)
- Trade stocks using ticker codes (e.g., 7203.T) or company names (e.g., Toyota)
- **Available Actions**:
  - **Buy**: Purchase stock shares
  - **Sell**: Sell owned shares
  - **Short**: Open short positions (150% margin requirement)
  - **Close Short**: Close short positions
- **Commission**: 0.2% per trade
- **Margin Calls**: Automatic liquidation when short positions hit 150% margin ratio
- **Position Tracking**: View all stock positions and P&L in real-time

### 🎰 Gambling Games

#### 🃏 Blackjack
- Minimum bet: ¥500
- Standard blackjack rules
- Blackjack pays 1.5x
- Interactive hit/stand buttons

#### 🏇 Horse Racing
- 6 horses per race featuring famous Japanese racehorses
- **Includes all Uma Musume characters!** (Special Week, Tokai Teio, Silence Suzuka, Gold Ship, Kitasan Black, and 80+ more)
- Tiered odds system:
  - **Favorite** ⭐: 1.8x payout
  - **Mid-tier** 🔵: 3.5x payout
  - **Longshot** 💎: 8.0x payout
- 5-stage animated race with exciting commentary
- Bet on first place win

#### 🎲 Cho-Han (丁半)
- Traditional Japanese dice game
- Bet on Even (Cho/丁) or Odd (Han/半)
- 2x payout on win
- Animated dice roll reveal

---

## 🚀 Installation

### Prerequisites
- Python 3.9 or higher
- Discord account
- Railway.app account (for free hosting)

### Local Setup

1. **Clone or download the bot files**
   ```bash
   cd japan-stock-bot
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and add your Discord bot token:
     ```
     DISCORD_BOT_TOKEN=your_actual_token_here
     ```

4. **Run the bot locally**
   ```bash
   python bot.py
   ```

---

## 🔧 Configuration

### Creating a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Navigate to the "Bot" section
4. Click "Add Bot"
5. Under "Token", click "Copy" to get your bot token
6. Under "Privileged Gateway Intents", enable:
   - ✅ Server Members Intent
   - ✅ Message Content Intent
7. Navigate to "OAuth2" → "URL Generator"
8. Select scopes:
   - ✅ `bot`
   - ✅ `applications.commands`
9. Select bot permissions:
   - ✅ Send Messages
   - ✅ Use Slash Commands
   - ✅ Embed Links
   - ✅ Read Message History
10. Copy the generated URL and use it to invite the bot to your server

---

## ☁️ Deployment to Railway.app

Railway.app offers a generous free tier perfect for hosting Discord bots.

### Step-by-Step Deployment

1. **Create Railway account**
   - Go to [Railway.app](https://railway.app)
   - Sign up with GitHub (recommended)

2. **Create new project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Authorize Railway to access your repositories
   - Select your bot repository

3. **Configure environment variables**
   - In your Railway project, click on your service
   - Go to "Variables" tab
   - Add the following variable:
     ```
     DISCORD_BOT_TOKEN=your_actual_token_here
     ```

4. **Deploy**
   - Railway will automatically detect Python and deploy
   - The bot will start running within 1-2 minutes
   - Check the "Deployments" tab for logs

5. **Monitor the bot**
   - View logs in the "Deployments" tab
   - Railway will automatically restart if the bot crashes
   - Database file (`japan_stock_bot.db`) is persisted in the service volume

### Railway Configuration

The bot includes a `railway.toml` file with optimal settings:
```toml
[build]
builder = "NIXPACKS"

[deploy]
startCommand = "python bot.py"
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10
```

### Free Tier Limits
- **Execution Time**: 500 hours/month (plenty for a single bot)
- **Memory**: 512MB (sufficient for this bot)
- **Storage**: 1GB (enough for the SQLite database)

---

## 🎮 Commands

All commands use Discord's slash command system. Type `/` in any channel to see available commands.

### 💴 Balance & Net Worth

#### `/balance`
Check your current yen balance and next weekly payout time.

**Example**:
```
/balance
```

**Output**:
```
💴 Your Balance
¥12,500,000

Next Weekly Payout
¥250,000 in 3d 14h
```

#### `/networth`
View complete financial breakdown including cash, stock positions, and short positions.

**Example**:
```
/networth
```

**Output**:
```
📊 Net Worth Breakdown

💴 Cash Balance: ¥8,450,000
📈 Stock Value: ¥3,200,000
📉 Short P&L: ¥-150,000
💰 Total Net Worth: ¥11,500,000

Stock Positions:
7203.T: 500 shares @ ¥5,800 = ¥2,900,000 (+¥400,000)
6758.T: 100 shares @ ¥3,000 = ¥300,000 (-¥50,000)

Short Positions:
9984.T: 200 shares shorted @ ¥8,500 | Current: ¥8,750 | P&L: -¥50,000
```

#### `/market`
Check if the Tokyo Stock Exchange is currently open and see the current time in Tokyo.

**Example**:
```
/market
```

**Output (when open)**:
```
🟢 Tokyo Stock Exchange - OPEN
Friday, February 14, 2026
10:30:45 AM JST

Market Status: ✅ Trading is active
Trading Hours:
Morning: 9:00 AM - 11:30 AM JST
Afternoon: 12:30 PM - 3:00 PM JST
```

**Output (when closed for holiday)**:
```
🔴 Tokyo Stock Exchange - CLOSED
Monday, February 23, 2026
02:15:30 PM JST

Market Status: ❌ Emperor's Birthday
Trading Hours:
Morning: 9:00 AM - 11:30 AM JST
Afternoon: 12:30 PM - 3:00 PM JST
(Mon-Fri, excluding holidays)
```

**Note**: You can still trade in the bot even when the real market is closed!

---

### 📊 Stock Trading

#### `/stock action:buy ticker:[ticker/name] shares:[number]`
Purchase stock shares.

**Parameters**:
- `action`: Buy
- `ticker`: Ticker code (e.g., 7203.T) or company name (e.g., Toyota)
- `shares`: Number of shares to buy

**Example**:
```
/stock action:Buy ticker:7203.T shares:100
```
or
```
/stock action:Buy ticker:Toyota shares:100
```

**Flow**:
1. Bot shows confirmation with price breakdown
2. Click "Confirm" to execute or "Cancel" to abort
3. Commission (0.2%) is automatically calculated

#### `/stock action:sell ticker:[ticker/name] shares:[number]`
Sell owned stock shares.

**Example**:
```
/stock action:Sell ticker:7203.T shares:50
```

**Shows**: Current price, commission, and profit/loss on the sale

#### `/stock action:short ticker:[ticker/name] shares:[number]`
Open a short position (bet on price decrease).

**Requirements**:
- 150% collateral of position value
- Commission fee (0.2%)

**Example**:
```
/stock action:Short ticker:9984.T shares:100
```

**Warning**: Unlimited risk if price rises. Automatic margin call at 150% ratio.

#### `/stock action:close_short ticker:[ticker/name] shares:[number]`
Close an existing short position.

**Example**:
```
/stock action:Close Short ticker:9984.T shares:100
```

**Shows**: Profit/loss and collateral return

#### `/stock action:price ticker:[ticker/name]`
Check current stock price without trading.

**Example**:
```
/stock action:Price Check ticker:Sony
```

---

### 🎲 Gambling

#### `/gamble game:blackjack amount:[bet]`
Play blackjack with standard rules.

**Parameters**:
- `game`: Blackjack
- `amount`: Bet amount (minimum ¥500)

**Example**:
```
/gamble game:Blackjack amount:10000
```

**Rules**:
- Blackjack pays 1.5x
- Dealer stands on 17
- Interactive hit/stand buttons

#### `/gamble game:horse amount:[bet]`
Bet on a simulated horse race.

**Parameters**:
- `game`: Horse Racing
- `amount`: Bet amount

**Example**:
```
/gamble game:Horse Racing amount:50000
```

**Features**:
- 6 horses with different odds
- Famous Japanese racehorse names (including all Uma Musume characters!)
- 5-stage animated race
- Betting on first place win only

**Odds**:
- ⭐ Favorite: 1.8x
- 🔵 Mid-tier: 3.5x
- 💎 Longshot: 8.0x

#### `/gamble game:chohan amount:[bet]`
Play cho-han (traditional Japanese dice game).

**Parameters**:
- `game`: Cho-Han (Dice)
- `amount`: Bet amount

**Example**:
```
/gamble game:Cho-Han (Dice) amount:25000
```

**Rules**:
- Bet on Even (Cho/丁) or Odd (Han/半)
- Two dice are rolled
- Win pays 2x (1:1 odds)
- Animated dice reveal

---

## 🎯 Game Mechanics

### Stock Market System

#### Market Hours
The bot tracks real Tokyo Stock Exchange (TSE) hours:
- **Morning Session**: 9:00 AM - 11:30 AM JST
- **Lunch Break**: 11:30 AM - 12:30 PM JST  
- **Afternoon Session**: 12:30 PM - 3:00 PM JST
- **Trading Days**: Monday - Friday (excluding Japanese public holidays)

**Japanese Public Holidays** (market closed):
- New Year (Jan 1-3)
- Coming of Age Day
- National Foundation Day (Feb 11)
- Emperor's Birthday (Feb 23)
- Vernal Equinox Day (Mar 20/21)
- Showa Day (Apr 29)
- Golden Week (May 3-5)
- Marine Day (Jul)
- Mountain Day (Aug 11)
- Respect for the Aged Day (Sep)
- Autumnal Equinox Day (Sep 22/23)
- Sports Day (Oct)
- Culture Day (Nov 3)
- Labor Thanksgiving Day (Nov 23)
- New Year's Eve (Dec 31)

**Important**: The `/market` command shows real-time market status, but **you can trade in this bot 24/7** regardless of actual market hours!

#### Price Updates
- Prices are fetched from Yahoo Finance API
- **Pre-cached stocks** refresh every 3 hours (~35 major companies)
- **Other TSE stocks** are fetched on-demand when you trade them
- Any valid Tokyo Stock Exchange ticker (format: XXXX.T) can be traded

#### Supported Stocks
The bot supports **any valid TSE ticker**, but pre-caches these popular stocks for faster access:

**Top Companies**:
- **7203.T** - Toyota Motor Corporation
- **6758.T** - Sony Group Corporation
- **9984.T** - SoftBank Group Corp.
- **6861.T** - Keyence Corporation
- **8306.T** - Mitsubishi UFJ Financial Group
- **9433.T** - KDDI Corporation
- **9432.T** - NTT (Nippon Telegraph & Telephone)
- **7974.T** - Nintendo Co., Ltd.
- And 27 more major companies...

**Additional Tradeable Companies** (fetched on-demand):
- Auto: Nissan (7201.T), Honda (7267.T), Mazda (7261.T), Suzuki (7269.T), Subaru (7270.T)
- Tech: Canon (7751.T), Nikon (7731.T), Sharp (6753.T), Fujitsu (6702.T), Toshiba (6502.T)
- Gaming: Capcom (9697.T), Konami (9766.T), Square Enix (9684.T), Bandai Namco (7832.T), Sega (6460.T)
- Airlines: JAL (9201.T), ANA (9202.T)
- Rail: JR East (9020.T), JR Central (9022.T), JR West (9021.T)
- Retail: Fast Retailing/Uniqlo (9983.T), Seven & i (3382.T), Rakuten (4755.T)
- Food & Beverage: Asahi (2502.T), Kirin (2503.T), Ajinomoto (2802.T), Nissin (2897.T)
- And many more!

**To trade any other TSE stock**:
1. Find the ticker code (e.g., on Yahoo Finance Japan)
2. Use the format `XXXX.T` where XXXX is the 4-digit code
3. The bot will fetch the price on-demand

**If a ticker doesn't work**:
- The ticker may not be listed on TSE
- Yahoo Finance may not have data for it
- Check that the format is correct (must end with .T)

#### Commission Structure
- **Rate**: 0.2% per transaction
- Applied to both buying and selling
- Deducted from proceeds when selling

**Example Commission Calculation**:
```
Buy 100 shares @ ¥10,000 each
Subtotal: ¥1,000,000
Commission (0.2%): ¥2,000
Total Cost: ¥1,002,000
```

#### Short Selling

**How it works**:
1. Borrow shares and sell them at current price
2. Put up 150% collateral (150% of position value)
3. Profit if price goes down, lose if price goes up
4. Close position by buying shares back

**Margin Call**:
- Triggered when losses exceed 50% of collateral
- Position is automatically liquidated
- User receives remaining collateral (if any)
- User is notified via DM

**Example**:
```
Short 100 shares of Stock X @ ¥10,000
Position value: ¥1,000,000
Required collateral: ¥1,500,000
Commission: ¥2,000
Total deducted: ¥1,502,000

If price rises to ¥15,000:
Loss: ¥500,000 (¥1,500,000 - ¥1,000,000)
Margin ratio: (¥1,500,000 - ¥500,000) / ¥1,500,000 = 66.7%
MARGIN CALL triggered! (below 66.7% threshold)
```

### Weekly Income

- **Amount**: ¥250,000 base (¥500,000 for server boosters)
- **Distribution**: Automatic every 7 days
- **Tracking**: Individually tracked per user
- **Check**: Use `/balance` to see time until next payout

### Gambling House Edge

The gambling games have the following expected returns:

- **Blackjack**: ~99% RTP (Return to Player) with optimal play
- **Horse Racing**: ~83% RTP (varies by odds chosen)
- **Cho-Han**: 100% RTP (fair 50/50 game with 1:1 payout)

---

## 🔍 Troubleshooting

### Bot doesn't respond to commands
1. Check that bot is online in Discord (green status)
2. Verify bot has proper permissions in the channel
3. Make sure slash commands are synced (can take up to 1 hour initially)
4. Check Railway logs for errors

### Stock prices not updating
- Stock cache refreshes every 3 hours
- If Yahoo Finance API is down, prices may be stale
- Check Railway logs for API errors
- The bot will continue working with cached prices

### Database issues
- Database is automatically created on first run
- If corrupted, stop the bot, delete `japan_stock_bot.db`, and restart
- **Warning**: This will reset all user data

### Weekly payouts not working
- Check Railway logs for task loop errors
- Verify bot has been running continuously
- Server booster detection requires proper intents (enable Members Intent)

### Commands not showing up
1. Ensure bot has `applications.commands` scope
2. Wait up to 1 hour for Discord to sync commands
3. Try kicking and re-inviting the bot
4. Check Railway logs for sync errors

### Railway deployment issues

**Bot won't start**:
- Check that `DISCORD_BOT_TOKEN` is set correctly in variables
- Review deployment logs for Python errors
- Ensure `requirements.txt` has all dependencies

**Bot keeps restarting**:
- Check logs for Python exceptions
- Verify Discord token is valid
- Make sure bot has proper intents enabled

**Out of memory**:
- Current bot should use ~100MB RAM
- If exceeding 512MB, check for memory leaks in logs
- May need to upgrade Railway plan

### Stock Trading Issues

**"Could not fetch price" error**:
- The ticker might not exist on Tokyo Stock Exchange
- Try using the exact ticker format: `XXXX.T` (e.g., `7203.T` not just `7203`)
- Verify the ticker exists on [Yahoo Finance](https://finance.yahoo.com/)
- Some smaller stocks might not have data available through Yahoo Finance API

**Can I trade any Japanese stock?**:
- Yes! The bot supports any valid TSE ticker
- ~35 major stocks are pre-cached for speed
- Other stocks are fetched on-demand when you trade them
- If you get an error, the stock may not be available through Yahoo Finance

**Stock prices seem outdated**:
- Pre-cached stocks update every 3 hours
- On-demand stocks fetch real-time prices when you trade
- Check `/market` to see if the real TSE is open (though bot trading works 24/7)

---

## 📚 Technical Details

### Database Schema

**users table**:
```sql
user_id INTEGER PRIMARY KEY
balance INTEGER
last_weekly TIMESTAMP
created_at TIMESTAMP
```

**stock_positions table**:
```sql
id INTEGER PRIMARY KEY
user_id INTEGER
ticker TEXT
shares INTEGER
avg_price REAL
```

**short_positions table**:
```sql
id INTEGER PRIMARY KEY
user_id INTEGER
ticker TEXT
shares INTEGER
avg_price REAL
collateral INTEGER
```

### Files Structure

```
japan-stock-bot/
├── bot.py                 # Main bot code
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .env                  # Your actual environment variables (git-ignored)
├── .gitignore           # Git ignore rules
├── railway.toml         # Railway deployment config
├── README.md            # This documentation
└── japan_stock_bot.db   # SQLite database (created automatically)
```

### Background Tasks

The bot runs two automatic background tasks:

1. **Weekly Payout** (runs every hour)
   - Checks all users for weekly income eligibility
   - Distributes ¥250,000 (or ¥500,000 for boosters)
   - Updates last payout timestamp

2. **Margin Call Check** (runs every hour)
   - Monitors all short positions
   - Calculates margin ratios
   - Liquidates positions below threshold
   - Notifies users via DM

---

## 🎨 Customization

### Adjusting Game Parameters

Edit these constants in `bot.py`:

```python
STARTING_BALANCE = 10_000_000      # Starting yen
WEEKLY_INCOME = 250_000            # Base weekly income
BOOSTER_MULTIPLIER = 2             # Multiplier for boosters
COMMISSION_RATE = 0.002            # 0.2%
MARGIN_CALL_THRESHOLD = 1.5        # 150%
BLACKJACK_MIN_BET = 500           # Minimum blackjack bet
CACHE_DURATION = timedelta(hours=3) # Stock price cache duration
```

### Adding More Stocks

Add ticker symbols to the `tickers` list in `refresh_stock_cache()`:

```python
tickers = [
    "7203.T",  # Toyota
    "6758.T",  # Sony
    # Add more here...
]
```

Add company name mappings in `search_ticker()`:

```python
company_map = {
    "TOYOTA": "7203.T",
    "SONY": "6758.T",
    # Add more here...
}
```

### Adding More Horses

Add names to the `FAMOUS_HORSES` list:

```python
FAMOUS_HORSES = [
    "Deep Impact",
    "Vodka",
    # Add more here...
]
```

---

## 📞 Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review Railway deployment logs
3. Verify Discord bot permissions and intents
4. Check Discord.py documentation: https://discordpy.readthedocs.io/

---

## 📜 License

This bot is provided as-is for personal use. Modify and distribute freely.

---

## ⚠️ Disclaimer

This bot is for entertainment purposes only. It simulates gambling and stock trading with virtual currency. No real money is involved. Always gamble responsibly in real life.

---

**Built with Discord.py | Hosted on Railway.app | Made with ❤️ for Discord communities**
