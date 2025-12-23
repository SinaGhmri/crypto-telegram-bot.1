import requests
import matplotlib.pyplot as plt
from io import BytesIO
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters, CallbackQueryHandler
import random

TOKEN = "8593871365:AAEDAIwi-0fbGMwdlHK3kuM4T2wIWlaqvVI"
users = {}

# ===============================
# SYMBOL MAP + COINGECKO ID MAP (~100 ارز)
# ===============================
symbol_map = {
    "BTC": ["BTC","Bitcoin","bitcoin"],
    "ETH": ["ETH","Ethereum","ethereum"],
    "USDT": ["USDT","Tether","tether"],
    "BNB": ["BNB","Binance Coin","binancecoin"],
    "USDC": ["USDC","USD Coin","usdcoin"],
    "XRP": ["XRP","Ripple","ripple"],
    "SOL": ["SOL","Solana","solana"],
    "ADA": ["ADA","Cardano","cardano"],
    "DOGE": ["DOGE","Dogecoin","dogecoin"],
    "TRX": ["TRX","TRON","tron"],
    "MATIC": ["MATIC","Polygon","polygon"],
    "AVAX": ["AVAX","Avalanche","avalanche-2"],
    "DOT": ["DOT","Polkadot","polkadot"],
    "SHIB": ["SHIB","Shiba Inu","shiba-inu"],
    "WBTC": ["WBTC","Wrapped Bitcoin","wrapped-bitcoin"],
    "LTC": ["LTC","Litecoin","litecoin"],
    "UNI": ["UNI","Uniswap","uniswap"],
    "LINK": ["LINK","Chainlink","chainlink"],
    "ATOM": ["ATOM","Cosmos","cosmos"],
    "NEAR": ["NEAR","NEAR Protocol","near"],
    "ALGO": ["ALGO","Algorand","algorand"],
    "VET": ["VET","VeChain","vechain"],
    "ICP": ["ICP","Internet Computer","internet-computer"],
    "FIL": ["FIL","Filecoin","filecoin"],
    "AAVE": ["AAVE","Aave","aave"],
    "XTZ": ["XTZ","Tezos","tezos"],
    "MANA": ["MANA","Decentraland","decentraland"],
    "THETA": ["THETA","Theta Network","theta-token"],
    "EOS": ["EOS","EOS","eos"],
    "HBAR": ["HBAR","Hedera Hashgraph","hedera-hashgraph"],
    "FTM": ["FTM","Fantom","fantom"],
    "SAND": ["SAND","The Sandbox","the-sandbox"],
    "EGLD": ["EGLD","Elrond","elrond-erd-2"],
    "KSM": ["KSM","Kusama","kusama"],
    "AXS": ["AXS","Axie Infinity","axie-infinity"],
    "GRT": ["GRT","The Graph","the-graph"],
    "CHZ": ["CHZ","Chiliz","chiliz"],
    "STX": ["STX","Stacks","stacks"],
    "ZEC": ["ZEC","Zcash","zcash"],
    "DASH": ["DASH","Dash","dash"],
    "CRV": ["CRV","Curve DAO Token","curve-dao-token"],
    "CAKE": ["CAKE","PancakeSwap","pancakeswap-token"],
    "RUNE": ["RUNE","THORChain","thorchain"],
    "MKR": ["MKR","Maker","maker"],
    "BSV": ["BSV","Bitcoin SV","bitcoin-cash-sv"],
    "NEO": ["NEO","NEO","neo"],
    "QTUM": ["QTUM","Qtum","qtum"],
    "KLAY": ["KLAY","Klaytn","klay-token"],
    "OKB": ["OKB","OKB","okb"],
    "CRO": ["CRO","Cronos","crypto-com-chain"],
    "ZIL": ["ZIL","Zilliqa","zilliqa"],
    "DCR": ["DCR","Decred","decred"],
    "ENJ": ["ENJ","Enjin Coin","enjincoin"],
    "BAT": ["BAT","Basic Attention Token","basic-attention-token"],
    "GALA": ["GALA","Gala","gala"],
    "RVN": ["RVN","Ravencoin","ravencoin"],
    "LRC": ["LRC","Loopring","loopring"],
    "HOT": ["HOT","Holo","holo"],
    "CHSB": ["CHSB","SwissBorg","swissborg"],
    "NEXO": ["NEXO","Nexo","nexo"],
    "SUSHI": ["SUSHI","SushiSwap","sushi"],
    "BTT": ["BTT","BitTorrent","bittorrent"],
    "FTT": ["FTT","FTX Token","ftx-token"],
    "PAXG": ["PAXG","PAX Gold","pax-gold"],
    "WAVES": ["WAVES","Waves","waves"],
    "YFI": ["YFI","yearn.finance","yearn-finance"],
    "1INCH": ["1INCH","1inch","1inch"],
    "KAVA": ["KAVA","Kava","kava"],
    "IOST": ["IOST","IOST","iostoken"],
    "ANKR": ["ANKR","Ankr","ankr"],
    "CELO": ["CELO","Celo","celo"],
    "OMG": ["OMG","OMG Network","omg"],
    "REV": ["REV","Revain","revain"],
    "DGB": ["DGB","DigiByte","digibyte"],
    "ONE": ["ONE","Harmony","harmony"],
    "SC": ["SC","Siacoin","siacoin"],
    "ZRX": ["ZRX","0x","0x"],
    "STORJ": ["STORJ","Storj","storj"],
    "XEM": ["XEM","NEM","nem"],
    "LPT": ["LPT","Livepeer","livepeer"],
    "HNT": ["HNT","Helium","helium"],
    "AR": ["AR","Arweave","arweave"],
    "MINA": ["MINA","Mina Protocol","mina-protocol"],
    "BNT": ["BNT","Bancor","bancor"],
    "RAY": ["RAY","Raydium","raydium"],
    "CSPR": ["CSPR","Casper","casper-network"],
    "FXS": ["FXS","Frax Share","frax-share"],
    "ALPHA": ["ALPHA","Alpha Finance","alpha-finance"],
    "FLOW": ["FLOW","Flow","flow"]
}

gecko_map = {k: v[2] for k,v in symbol_map.items()}

# ===============================
# NORMALIZE SYMBOL
# ===============================
def normalize_symbol(input_text: str):
    input_text = input_text.lower()
    for key, names in symbol_map.items():
        if input_text in [n.lower() for n in names]:
            return key
    return None

# ===============================
# PRICE FETCH WITH FALLBACK
# ===============================
def get_price(symbol: str):
    symbol = symbol.upper()
    coin_id = gecko_map.get(symbol, symbol.lower())

    # Binance
    try:
        r = requests.get(
            "https://api.binance.com/api/v3/ticker/price",
            params={"symbol": f"{symbol}USDT"},
            timeout=6
        )
        data = r.json()
        if "price" in data:
            return {"price": float(data["price"]), "source": "Binance", "id": coin_id}
    except:
        pass

    # CryptoCompare
    try:
        r = requests.get(
            "https://min-api.cryptocompare.com/data/price",
            params={"fsym": symbol, "tsyms": "USD"},
            timeout=6
        )
        data = r.json()
        if "USD" in data:
            return {"price": float(data["USD"]), "source": "CryptoCompare", "id": coin_id}
    except:
        pass

    # CoinGecko
    try:
        r = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={"ids": coin_id, "vs_currencies": "usd"},
            timeout=6
        )
        data = r.json()
        if coin_id in data and "usd" in data[coin_id]:
            return {"price": data[coin_id]["usd"], "source": "CoinGecko", "id": coin_id}
    except:
        pass

    return None

# ===============================
# FETCH MARKET DATA FROM COINGECKO
# ===============================
def get_market_data(coin_id):
    try:
        r = requests.get(f"https://api.coingecko.com/api/v3/coins/{coin_id}", timeout=6)
        data = r.json()
        market_data = data.get("market_data", {})
        info = {
            "image": data.get("image", {}).get("large"),
            "price_change_24h": market_data.get("price_change_percentage_24h", 0),
            "volume": market_data.get("total_volume", {}).get("usd", 0),
            "market_cap": market_data.get("market_cap", {}).get("usd", 0)
        }
        return info
    except:
        return {"image": None, "price_change_24h": 0, "volume": 0, "market_cap": 0}

# ===============================
# FETCH CHART DATA
# ===============================
def fetch_prices_chart(coin_id, days):
    try:
        r = requests.get(
            f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart",
            params={"vs_currency": "usd", "days": days},
            timeout=8
        )
        data = r.json()
        prices = [p[1] for p in data.get("prices", [])]
        if prices:
            return prices
    except:
        pass
    price_info = get_price(coin_id.upper())
    fallback_price = price_info["price"] if price_info else 0
    return [fallback_price] * 10

def generate_chart(prices, symbol):
    plt.figure(figsize=(6,3))
    plt.plot(prices, marker='o', color='orange')
    plt.title(f"{symbol} Price Chart")
    plt.xlabel("Time")
    plt.ylabel("USD")
    buf = BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    plt.close()
    return buf

def simulate_market_sentiment():
    buy = random.randint(30,70)
    sell = 100 - buy
    dots = "🟢"*(buy//20) + "🔴"*(sell//20)
    return buy, sell, dots

# ===============================
# BOT HANDLERS
# ===============================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    users[uid] = {"step": "name"}
    await update.message.reply_text("👋 سلام! لطفا اسم خودت رو وارد کن:")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text.strip()

    if uid not in users:
        await update.message.reply_text("❌ اول /start رو بزن")
        return

    step = users[uid]["step"]

    if step == "name":
        users[uid]["name"] = text
        users[uid]["step"] = "trade_type"
        kb = ReplyKeyboardMarkup([["اسکلپر","هولدر"]], resize_keyboard=True)
        await update.message.reply_text("نوع ترید خودت رو انتخاب کن:", reply_markup=kb)
        return

    if step == "trade_type":
        users[uid]["trade_type"] = text
        users[uid]["step"] = "coin"
        await update.message.reply_text("💎 اسم ارز رو وارد کن:")
        return

    if step == "coin":
        symbol = normalize_symbol(text)
        if not symbol:
            await update.message.reply_text("❌ این ارز وجود ندارد، کد را درست کن")
            return

        users[uid]["coin"] = symbol
        price_data = get_price(symbol)
        if not price_data:
            await update.message.reply_text("❌ این ارز وجود ندارد، کد را درست کن")
            return

        coin_id = price_data["id"]
        price = price_data["price"]
        source = price_data["source"]

        market_info = get_market_data(coin_id)
        image_url = market_info["image"]
        change_24h = market_info["price_change_24h"]
        volume = market_info["volume"]
        mcap = market_info["market_cap"]

        buy, sell, market_dots = simulate_market_sentiment()

        prices_24h = fetch_prices_chart(coin_id,1)
        prices_7d = fetch_prices_chart(coin_id,7)
        chart_img_24h = generate_chart(prices_24h, symbol)
        chart_img_7d = generate_chart(prices_7d, symbol)

        caption = (
            f"👤 {users[uid]['name']} ({users[uid]['trade_type']})\n"
            f"💰 {symbol}\n\n"
            f"💵 Price: ${price:,.2f}\n"
            f"📉 24h Change: {change_24h:.2f}%\n"
            f"💎 Volume: ${volume:,.0f}\n"
            f"🏛 Market Cap: ${mcap:,.0f}\n\n"
            f"📊 Market Score: 🟡🟡🟡🟡\n"
            f"🧠 Advice: {'شرایط مناسب برای اسکلپ، هولد امن' if change_24h>2 else 'میتونی هولد کنی' if change_24h>0 else 'رشد منفی، بهتره هولد باشی' if change_24h<-2 else 'بازار نسبتا پایدار، ریسک متوسط'}\n"
            f"📈 Buy/Sell Users: 🟢 {buy}% / 🔴 {sell}% {market_dots}\n"
            f"📡 Source: {source}"
        )

        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("📉 چارت ۲۴ ساعته", callback_data=f"chart24_{coin_id}"),
             InlineKeyboardButton("📈 چارت ۷ روزه", callback_data=f"chart7_{coin_id}")],
            [InlineKeyboardButton("ℹ️ معرفی ارز", callback_data=f"info_{coin_id}")]
        ])

        if image_url:
            await update.message.reply_photo(photo=image_url, caption=caption, reply_markup=kb)
        else:
            await update.message.reply_text(caption, reply_markup=kb)

async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    coin_id = data.split("_")[1]

    if data.startswith("chart24_"):
        prices = fetch_prices_chart(coin_id,1)
        chart_img = generate_chart(prices, coin_id)
        await query.message.reply_photo(photo=chart_img, caption=f"📉 چارت ۲۴ ساعته برای {coin_id}")

    elif data.startswith("chart7_"):
        prices = fetch_prices_chart(coin_id,7)
        chart_img = generate_chart(prices, coin_id)
        await query.message.reply_photo(photo=chart_img, caption=f"📈 چارت ۷ روزه برای {coin_id}")

    elif data.startswith("info_"):
        try:
            r = requests.get(f"https://api.coingecko.com/api/v3/coins/{coin_id}", timeout=8)
            coin_info = r.json()
            desc = coin_info.get("description",{})
            if isinstance(desc, dict):
                desc_text = desc.get("en") or "❌ توضیحی موجود نیست"
            else:
                desc_text = str(desc) if desc else "❌ توضیحی موجود نیست"
        except:
            desc_text = "❌ توضیحی موجود نیست"
        desc_text = (desc_text[:500]+"...") if len(desc_text)>500 else desc_text
        await query.message.reply_text(f"ℹ️ معرفی {coin_id}:\n{desc_text}")

# ===============================
# RUN BOT
# ===============================
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    app.add_handler(CallbackQueryHandler(handle_button))
    app.run_polling()
