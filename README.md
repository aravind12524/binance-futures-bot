# 🚀 Binance Futures Trading Bot (Python)

This project is a Python-based automated trading bot built for **Binance Futures Testnet**. It allows users to test trading strategies safely using demo funds.

---

## 📌 Features

- Place **Market Orders**
- Place **Limit Orders**
- Place **Stop-Limit Orders** (Bonus)
- View **Account Balance**
- View **Open Orders**
- **Check Order Status**
- **Cancel Orders**
- Built-in **Logging System**
- Safe Testnet support

---

## 🛠 Tech Stack

- Python
- Binance Futures Testnet API
- `python-binance`
- `dotenv`
- `logging`

---

## 📦 Installation

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/binance-futures-bot.git
cd binance-futures-bot
```

### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Configure API

Create a file named **`.env`** and paste:

```
API_KEY=YOUR_TESTNET_API_KEY
API_SECRET=YOUR_TESTNET_SECRET_KEY
TESTNET=True
```

⚠️ **Never upload real API keys or `.env` file to GitHub.**

---

## ▶️ Run the Bot

```bash
python trading_bot.py
```

You will see a menu like:

```
1. Place Market Order
2. Place Limit Order
3. Place Stop-Limit Order
4. Check Order Status
5. View Open Orders
6. Cancel Order
7. View Account Balance
8. Exit
```

---

## 📁 Project Structure

```
📦 binance-futures-bot
 ┣ 📜 trading_bot.py
 ┣ 📜 README.md
 ┣ 📜 .env  (not uploaded)
 ┣ 📜 requirements.txt
 ┗ 📂 logs/
```

---

## ⚠ Disclaimer

This project is for **educational purposes only**.

Trading cryptocurrency involves financial risk — use real funds at your own responsibility.

---

## 🧑‍💻 Author

**Aravind Narayanan**

---

### ⭐ If you like this project, don't forget to star the repository!

