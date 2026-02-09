import telebot, requests, re, os, socket, random, json
from bs4 import BeautifulSoup

# ================== CONFIG ==================
BOT_TOKEN = "7500596128:AAGaT2OipZCktPEGHzLhYcKQNG9CZihUrxg"
ADMIN_ID = 8167564963
USERS_FILE = "authorized_users.json"

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

WELCOME_IMAGES = [
    "https://graph.org/file/ea1bdd3a3ab8233566732-11cf1c6f508aa96364.jpg",
    "https://graph.org/file/553cbcf1e6a69e06d9db5-a06a6e16f011e64220.jpg",
    "https://graph.org/file/7675155a12c19eac92f27-c62d38a52cb53838bb.jpg",
    "https://graph.org/file/e1fb25d0dde27225fe1d8-2b3ee1fc3db84ba3fa.jpg",
    "https://graph.org/file/4cea17ce916bf10b0e858-63cdbd653796bb45e7.jpg",
    "https://graph.org/file/cfa68dde19560b09c2eae-f5894b54bdaa2a0bef.jpg",
    "https://graph.org/file/8833b62525b92d53cd6e1-4a37efc8f0a71a40a0.jpg",
    "https://graph.org/file/42a8fe21ed516668d87e7-55b7f05a6ca60be97c.jpg",
    "https://graph.org/file/ccd06ec2c5bc9ec75f712-610f4e9abf0e6fdc7c.jpg",
    "https://graph.org/file/abda4dc4e8d951fb98253-12261c70a270b4a3a6.jpg",
    "https://graph.org/file/7204bd596deccc8b38667-be1e506a8ebc493cdb.jpg",
    "https://graph.org/file/9a02c9f36c91a040be352-73f71318b034f4d649.jpg",
    "https://graph.org/file/9a3474e011987213958e6-dd481e1d4356bba3c6.jpg",
    "https://graph.org/file/0c4e80f595c7396948d1c-45cb90568a6dc85170.jpg",
    "https://graph.org/file/bdf550b58da16341aeb2e-89f30044dfc75fbc53.jpg",
    "https://graph.org/file/17c0ef1a5ff0357d1634d-769d3b0fecc67db30f.jpg",
    "https://graph.org/file/f9714d31840b2095fa67b-10b77e5a18386f57a0.jpg"
]

# === FULL PAYMENT GATEWAYS ===
PAYMENT_GATEWAYS = [
    "paypal","stripe","razorpay","paytm","google pay","cashapp","apple pay",
    "amazon pay","square","adyen","authorize.net","wepay","skrill","neteller",
    "braintree","worldpay","payoneer","2checkout","klarna","afterpay","shopify","affirm",
    "bluepay","payu","ingenico","firstdata","payza","ccavenue","mollie",
    "fastspring","eway","verifone","fortumo","alipay","wechat pay","unionpay",
    "mercado pago","pagseguro","iyzico","yandex money","qiwi","webmoney",
    "sofort","giropay","trustly","sezzle","zip pay","zip money","openpay",
    "viva wallet","swish","vipps","mobilepay","paysera","bluesnap","billdesk",
    "doku","paysafecard","payco","khipu","toss","clip","ebanx","mpesa","pesapal",
    "bhim","bkash","bpay","easypaisa","nagad","phonepe","payline","opayo",
    "cybersource","credorax","eprocessing network","global collect","elavon",
    "payonline","paysky","mangopay","fpx","molpay","duitnow","grabpay","ovo",
    "gopay","dana","shopeepay","tng","promptpay","airpay","coinbase commerce",
    "coinpayments","bitpay","paytabs","liqpay","skrill 1-tap","myfatoorah",
    "hyperpay","payu latam","cielo","rede","gatewaybrasil","safrapay",
    "paygate","paystack","flutterwave","moncash","instamojo","cashfree",
    "ncell pay","esewa","boost","fawry","valyou","sslcommerz"
]

# ---------- USER STORAGE ----------
def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE,"r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE,"w") as f:
        json.dump(users,f)

def is_authorized(uid):
    return uid == ADMIN_ID or uid in load_users()

# ---------- HELPERS ----------
def normalize_url(url):
    url = url.strip()
    if not url.startswith(("http://","https://")):
        url = "http://" + url
    return url

def is_valid_url(url):
    regex = re.compile(
        r'^(?:http|ftp)s?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}|'
        r'\[?[A-F0-9]*:[A-F0-9:]+\]?)'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return re.match(regex, url) is not None

def find_payment_gateways(html_data):
    html_lower = html_data.lower()
    found = [g for g in PAYMENT_GATEWAYS if g in html_lower]
    return sorted(set([g.title() for g in found]))

def check_captcha(html_data):
    return any(k in html_data.lower() for k in ['captcha','robot','verification'])

def check_cloudflare(headers):
    return "server" in headers and headers["server"].lower()=="cloudflare"

def check_3d_secure(html_data):
    return any(k in html_data.lower() for k in ["3d secure","verified by visa","mastercard securecode"])

def check_otp_required(html_data):
    return any(k in html_data.lower() for k in ["otp","one-time password","verification code"])

def check_payment_info(html_data):
    html_data = html_data.lower()
    if "cvv" in html_data and "cvc" in html_data:
        return "Both CVV and CVC Required"
    return "CVV Required" if "cvv" in html_data else "CVC Required" if "cvc" in html_data else "No CVV/CVC Required"

def check_inbuilt_payment_system(html_data):
    return any(k in html_data.lower() for k in ["native payment","integrated payment","built-in checkout"])

def extract_page_meta(html_data,url):
    soup = BeautifulSoup(html_data,"html.parser")
    title = soup.title.string.strip() if soup.title else "N/A"
    desc_tag = soup.find("meta",attrs={"name":"description"}) or soup.find("meta",attrs={"property":"og:description"})
    description = desc_tag["content"].strip() if desc_tag and desc_tag.get("content") else "N/A"
    icon_tag = soup.find("link",rel=lambda x:x and "icon" in x.lower())
    if icon_tag and icon_tag.get("href"):
        href = icon_tag["href"]
        icon = href if href.startswith("http") else (url.rstrip("/")+ "/" + href.lstrip("/"))
    else:
        icon="N/A"
    return title,description,icon

def get_server_ip(url):
    try:
        host = re.sub(r'^https?://','',url).split('/')[0]
        return socket.gethostbyname(host)
    except:
        return "N/A"

def get_ip_country(ip):
    try:
        r = requests.get(f"https://ipapi.co/{ip}/country_name/",timeout=5)
        if r.status_code==200:
            return r.text.strip()
    except:
        return "N/A"

def detect_platform(html_data,headers):
    txt=html_data.lower()
    if 'woocommerce' in txt or 'wp-content/plugins/woocommerce' in txt:
        return "WordPress (WooCommerce)"
    if 'wp-content' in txt or 'wp-includes' in txt:
        return "WordPress"
    if 'shopify' in txt or 'cdn.shopify.com' in txt:
        return "Shopify"
    if 'magento' in txt: return "Magento"
    if 'prestashop' in txt: return "PrestaShop"
    if 'wix.com' in txt: return "Wix"
    if 'bigcommerce' in txt: return "BigCommerce"
    if 'squarespace' in txt: return "Squarespace"
    if 'weebly' in txt: return "Weebly"
    if 'joomla' in txt: return "Joomla"
    server=headers.get('x-powered-by','')+headers.get('server','')
    if 'php' in server.lower(): return "Custom PHP"
    return "Unknown/Custom"

def detect_login_register(html_data):
    soup = BeautifulSoup(html_data, "html.parser")
    login_links = soup.find_all('a', href=re.compile(r'login|signin', re.I))
    login_forms = soup.find_all('form', {'id': re.compile('login', re.I)}) + soup.find_all('form', {'class': re.compile('login', re.I)})
    login_detected = bool(login_links or login_forms)

    register_links = soup.find_all('a', href=re.compile(r'register|signup', re.I))
    register_forms = soup.find_all('form', {'id': re.compile('register|signup', re.I)}) + soup.find_all('form', {'class': re.compile('register|signup', re.I)})

    for form in soup.find_all('form'):
        inputs = form.find_all('input', {'name': re.compile(r'user|email|password|confirm', re.I)})
        if inputs:
            register_forms.append(form)

    register_detected = bool(register_links or register_forms)
    return login_detected, register_detected

def check_url(url):
    url = normalize_url(url)
    headers={'User-Agent':'Mozilla/5.0'}
    try:
        r = requests.get(url,headers=headers,timeout=15,allow_redirects=True)
        r.raise_for_status()
        html_data = r.text

        data={}
        data["gateways"]=find_payment_gateways(html_data)
        data["captcha"]=check_captcha(html_data)
        data["cloudflare"]=check_cloudflare(r.headers)
        data["3d_secure"]=check_3d_secure(html_data)
        data["otp"]=check_otp_required(html_data)
        data["cvv_cvc"]=check_payment_info(html_data)
        data["inbuilt"]=check_inbuilt_payment_system(html_data)
        data["title"],data["description"],data["icon"]=extract_page_meta(html_data,url)
        data["ip"]=get_server_ip(url)
        data["country"]=get_ip_country(data["ip"]) if data["ip"]!="N/A" else "N/A"
        data["platform"]=detect_platform(html_data,r.headers)
        data["login"],data["register"]=detect_login_register(html_data)
        data["status_code"]=r.status_code
        return data
    except:
        return None

# ---------- /start ----------
@bot.message_handler(commands=["start"])
def start(m):
    pic = random.choice(WELCOME_IMAGES)
    caption = (
        "<blockquote>🌐 <b>URL Checker Bot</b></blockquote>\n\n"
        "👨‍💻 <b>Developer:</b> @Akarshxd\n"
        "🔎 <b>Purpose:</b> Website & Payment Gateway Analyzer\n\n"
        "💡 <b>How to use:</b>\n"
        "• <code>/url example.com</code>\n\n"
        "⚠️ <b>Note:</b> For educational & security use only."
    )
    bot.send_photo(m.chat.id, pic, caption=caption, has_spoiler=True)

# ---------- /adduser ----------
@bot.message_handler(commands=["adduser"])
def add_user(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m,"🚫 Admin only.")
        return
    parts = m.text.split()
    if len(parts)<2:
        bot.reply_to(m,"Usage: /adduser 123456789")
        return
    try:
        uid = int(parts[1])
    except:
        bot.reply_to(m,"❌ User ID must be number.")
        return
    users = load_users()
    if uid not in users:
        users.append(uid)
        save_users(users)
        bot.reply_to(m,f"✅ User {uid} added.")
    else:
        bot.reply_to(m,"ℹ️ Already authorized.")

# ---------- /removeuser ----------
@bot.message_handler(commands=["removeuser"])
def remove_user(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m,"🚫 Admin only.")
        return
    parts = m.text.split()
    if len(parts)<2:
        bot.reply_to(m,"Usage: /removeuser 123456789")
        return
    try:
        uid = int(parts[1])
    except:
        bot.reply_to(m,"❌ User ID must be number.")
        return
    users = load_users()
    if uid in users:
        users.remove(uid)
        save_users(users)
        bot.reply_to(m,f"❌ User {uid} removed.")
    else:
        bot.reply_to(m,"ℹ️ User not found.")

# ---------- /url ----------
@bot.message_handler(commands=["url"])
def url_cmd(m):
    if not is_authorized(m.from_user.id):
        bot.reply_to(m,"🚫 You are not authorized to use this bot.")
        return

    parts = m.text.split(maxsplit=1)
    if len(parts)<2:
        bot.reply_to(m,"❌ Usage: /url example.com")
        return

    url = parts[1]
    bot.send_message(m.chat.id,"🔍 Fetching website info...")

    data = check_url(url)
    if not data:
        bot.send_message(m.chat.id,"❌ Failed to fetch data.")
        return

    pic = random.choice(WELCOME_IMAGES)

    final = f"""<b>🌐 WEBSITE:</b> {url}
━━━━━━━━━━━━━━
<b>⌯TITLE:</b> <span class="tg-spoiler">{data['title']}</span>
<blockquote><b>⌯DESCRIPTION: {data['description']}</b></blockquote>
<b>⌯IP: {data['ip']} ({data['country']})</b>
<b>⌯PLATFORM: {data['platform']}</b>
<b>⌯LOGIN: {data['login']} | REGISTER: {data['register']}</b>
<blockquote><b>⌯GATEWAYS: {', '.join(data['gateways']) if data['gateways'] else 'None'}</b></blockquote>
<b>⌯3D SECURE: {data['3d_secure']}
⌯OTP: {data['otp']}
⌯CVV/CVC: {data['cvv_cvc']}
⌯INBUILT: {data['inbuilt']}
⌯CLOUDFLARE: {data['cloudflare']}
⌯CAPTCHA: {data['captcha']}       
⌯STATUS CODE: {data['status_code']}
<blockquote>⌯DEV: @Akarshxd</blockquote>
</b>
"""


    caption = f"<b>⌯ URL Checked Successfully✅</b>\n━━━━━━━━━━━━━━\n{final}"

    for part in [caption[i:i+900] for i in range(0,len(caption),900)]:
        bot.send_photo(m.chat.id, pic, caption=part, has_spoiler=True)

# ---------- NEW: TXT FILE HANDLER (ADDED ONLY THIS) ----------
@bot.message_handler(content_types=["document"])
def handle_txt_file(m):
    if not is_authorized(m.from_user.id):
        bot.reply_to(m,"🚫 You are not authorized to use this bot.")
        return

    if not m.document.file_name.lower().endswith(".txt"):
        bot.reply_to(m,"❌ Please send a .txt file containing URLs.")
        return

    status = bot.reply_to(m, "📂 File received. Scanning URLs...")

    file_info = bot.get_file(m.document.file_id)
    downloaded = bot.download_file(file_info.file_path)

    input_path = f"input_{m.from_user.id}.txt"
    output_path = f"result_{m.from_user.id}.txt"

    with open(input_path,"wb") as f:
        f.write(downloaded)

    with open(input_path,"r",encoding="utf-8",errors="ignore") as f:
        urls = [line.strip() for line in f if line.strip()]

    results = []

    for i, url in enumerate(urls, start=1):
        data = check_url(url)
        if not data:
            results.append(f"[{i}] {url}\n❌ ERROR FETCHING DATA\n\n")
            continue

        block = f"""
[{i}] {url}
TITLE: {data['title']}
DESCRIPTION: {data['description']}
IP: {data['ip']} ({data['country']})
PLATFORM: {data['platform']}
LOGIN: {data['login']} | REGISTER: {data['register']}
GATEWAYS: {', '.join(data['gateways']) if data['gateways'] else 'None'}
3D SECURE: {data['3d_secure']}
OTP: {data['otp']}
CVV/CVC: {data['cvv_cvc']}
INBUILT: {data['inbuilt']}
CLOUDFLARE: {data['cloudflare']}
CAPTCHA: {data['captcha']}
STATUS CODE: {data['status_code']}
━━━━━━━━━━━━━━━━━━━━

"""
        results.append(block)

    with open(output_path,"w",encoding="utf-8") as f:
        f.write("".join(results))

    with open(output_path,"rb") as f:
        bot.send_document(m.chat.id, f, caption="📄 Scan Complete – Your Result File")

    os.remove(input_path)
    os.remove(output_path)

# ---------- RUN ----------
print("🤖 Bot running...")
bot.infinity_polling()
