# 🌐 URL Checker Telegram Bot

A powerful Telegram bot that analyzes websites and detects **payment gateways, security features, platform details, and login/register systems**.  
Built for educational & security research purposes.

---

## ✨ Features

- 🔍 Analyze any website via `/url`
- 💳 Detects **Payment Gateways** (PayPal, Stripe, Razorpay, etc.)
- 🛡️ Checks for:
  - CAPTCHA
  - Cloudflare
  - 3D Secure
  - OTP / Verification
  - CVV / CVC Requirement
- 🏗️ Detects Platform:
  - WordPress / WooCommerce
  - Shopify
  - Magento
  - Wix / Squarespace / Joomla, etc.
- 🔐 Admin system:
  - Add / Remove authorized users
- 📂 Bulk URL scanning via `.txt` file upload
- 📄 Generates result file automatically

---

## 🚀 Commands

| Command | Description |
|--------|------------|
| `/start` | Start the bot |
| `/url example.com` | Scan a website |
| `/adduser <id>` | Add authorized user (Admin only) |
| `/removeuser <id>` | Remove user (Admin only) |
| Send `.txt` file | Bulk scan URLs |

---

## 📦 Requirements

Install dependencies:

## bash
```pip install pyTelegramBotAPI requests beautifulsoup4```
## ⚙️ Setup

BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
ADMIN_ID = YOUR_TELEGRAM_ID
Run the bot:

python bot.py
## 📂 Bulk Scan (TXT File)
Send a .txt file containing URLs like:

example.com
google.com
shopify.com
The bot will return a result.txt with full analysis.

## ⚠️ Disclaimer
This project is for educational & security research purposes only.
Do NOT use it for illegal or unethical activities.

## 👨‍💻 Developer
Akarsh (akarshxs)
Telegram: @Akarshxd
GitHub: https://github.com/akarshxs

## ⭐ If you like this project, don’t forget to star the repo!


---

If you want, I can also:
✔ Add **badges**
✔ Add **screenshots section**
✔ Make a **short & stylish GitHub profile version** 😎
