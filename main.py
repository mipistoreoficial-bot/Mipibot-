import discord
from discord.ext import commands, tasks
import asyncio, json, os, traceback, random
from datetime import datetime, timedelta
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import yt_dlp
from emojis import E, PE
TOKEN = os.getenv("DISCORD_TOKEN")
VOICE_CHANNEL_ID = int(os.getenv("VOICE_CHANNEL_ID", "0"))
SPOTIFY_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
sp = None
if SPOTIFY_ID and SPOTIFY_SECRET:
    try: sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(client_id=SPOTIFY_ID, client_secret=SPOTIFY_SECRET))
    except: pass
ydl_opts = {'format': 'bestaudio/best', 'quiet': True, 'noplaylist': True, 'default_search': 'ytsearch', 'extract_flat': False, 'no_warnings': True}
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
intents.dm_messages = True
intents.voice_states = True
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)
ADMIN_IDS = [123456789012345678]
LOG_CHANNEL_ID = 1577221997166067754
VOUCH_CHANNEL_ID = 1577220207313682434
REPUTATION_CHANNEL_ID = 1577220129840955422
WELCOME_CHANNEL_ID = 1577133772325781554
TICKET_CATEGORY_ID = 1577220968865079338
STATUS_SHOP_CHANNEL_ID = 1577218560084934740
OPERATIONAL_CHANNEL_ID = 1577218742008418365
TOP_SULTAN_CHANNEL_ID = 1577219956251164722
TOP_SULTAN_MSG_FILE = "topsultan_msg.json"
STATUS_MSG_FILE = "status_msg.json"
OPERATIONAL_MSG_FILE = "operational_msg.json"
BANNER_MIPI = "https://raw.githubusercontent.com/mipistore/mipi-music-bot/main/IMG_7920.jpeg"
def is_admin_ctx(ctx):
    user = getattr(ctx, "author", None) or getattr(ctx, "user", None)
    if user is None: return False
    if user.id in ADMIN_IDS: return True
    perms = getattr(user, "guild_permissions", None) or getattr(ctx, "permissions", None)
    if perms and getattr(perms, "administrator", False): return True
    return False
PINK = 0xFF70A6
BLUE = 0x5865F2
DARK = 0x2B2D31
GREEN = 0x57F287
GOLD = 0xFEE75C
RED = 0xED4245
PURPLE = 0x9B59B6
PL_FILE = "pricelist.json"
TICKET_FILE = "ticket_counter.json"
VOUCH_FILE = "vouch_counter.json"
REP_FILE = "reputation_counter.json"
CFG_FILE = "config.json"
PAY_FILE = "pay_config.json"
STOCK_FILE = "stock.json"
PROMO_FILE = "promo.json"
LEVEL_FILE = "level.json"
AFK_FILE = "afk.json"
ORDER_FILE = "orders.json"
BLACKLIST_FILE = "blacklist.json"
WARN_FILE = "warn.json"
GIVE_FILE = "giveaway.json"
SALDO_FILE = "saldo.json"
def log_error(t, e):
    print(f"ERROR {t} {e}"); traceback.print_exc()
def now_str(): return datetime.now().strftime("%m/%d/%y %H:%M")
def today(): return datetime.now().strftime("%Y-%m-%d")
def jload(f, default):
    try: return json.load(open(f))
    except: return default
def jsave(f, d):
    try: json.dump(d, open(f, "w"), indent=2)
    except Exception as e: log_error("JSAVE", e)
async def safe_delete(m):
    try: await m.delete()
    except: pass
CFG_DEFAULT = {"banner": BANNER_MIPI, "welcome_on": True, "dm_promo_on": True, "dm_review_on": True, "welcome_text": "Selamat Datang di MIPI STORE!", "promo_text": "Halo! Lagi cari Robux murah dan aman? MIPI STORE tempatnya!", "ticket_category": "TICKET", "shop_name": "MIPI STORE", "maintenance": False, "join_reward": 50, "daily_reward": 100, "shop_status": "open", "open_time": "08:00", "close_time": "23:00", "status_reason": ""}
def load_cfg():
    try:
        d = json.load(open(CFG_FILE))
        for k, v in CFG_DEFAULT.items():
            if k not in d: d[k] = v
        return d
    except:
        json.dump(CFG_DEFAULT, open(CFG_FILE, "w"), indent=2); return CFG_DEFAULT
def save_cfg(d):
    try: json.dump(d, open(CFG_FILE, "w"), indent=2)
    except Exception as e: log_error("SAVE_CFG", e)
def CFG(k): return load_cfg().get(k, CFG_DEFAULT.get(k))
PAY_DEFAULT = {"qris_url": BANNER_MIPI, "qris_name": "MIPI STORE", "dana": "0812-XXXX-XXXX", "dana_name": "Rafii", "ovo": "0812-XXXX-XXXX", "ovo_name": "Rafii", "gopay": "0812-XXXX-XXXX", "gopay_name": "Rafii", "bank": "BCA - 1234567890 a.n Rafii", "bank2": "DANA - 0812XXXXXXX a.n Rafii", "pulsa": "0812-XXXX-XXXX (Telkomsel)", "shopeepay": "0812-XXXX-XXXX", "note": "Kirim bukti TF ke tiket! Jangan TF sebelum admin konfirmasi!"}
def load_pay():
    try:
        d = json.load(open(PAY_FILE))
        for k, v in PAY_DEFAULT.items():
            if k not in d: d[k] = v
        return d
    except:
        json.dump(PAY_DEFAULT, open(PAY_FILE, "w"), indent=2); return PAY_DEFAULT
def save_pay(d):
    try: json.dump(d, open(PAY_FILE, "w"), indent=2)
    except Exception as e: log_error("SAVE_PAY", e)
def PAY(k): return load_pay().get(k, PAY_DEFAULT.get(k, "-"))
STOCK_DEFAULT = {"vilog": 10000, "send": 10000, "payout": 5000, "nitro": 5, "offsale": 20, "limited": 10, "serverboost": 100, "robloxplus": 50, "jasabot": 999, "jasasetup": 999, "perbaikidc": 999}
def load_stock(): return jload(STOCK_FILE, STOCK_DEFAULT)
def save_stock(d): jsave(STOCK_FILE, d)
def add_stock(k, n):
    d = load_stock(); d[k] = d.get(k, 0) + n; save_stock(d); return d[k]
PROMO_DEFAULT = [{"code": "MIPI10", "disc": 10, "desc": "Diskon 10 persen All Item", "active": True}, {"code": "WELCOME20", "disc": 20, "desc": "Diskon 20 persen Buat Member Baru", "active": True}, {"code": "GACOR15", "disc": 15, "desc": "Diskon 15 persen Gacor", "active": True}]
def load_promo(): return jload(PROMO_FILE, PROMO_DEFAULT)
def save_promo(d): jsave(PROMO_FILE, d)
def check_promo(code):
    for p in load_promo():
        if p["code"].lower() == code.lower() and p.get("active", True): return p
    return None
PRICELIST_DEFAULT = {"vilog": {"title": "Robux Vilog", "emoji": "vilog", "items": "100 Robux - Rp 18.500\n200 Robux - Rp 35.000\n300 Robux - Rp 51.000\n400 Robux - Rp 68.000\n500 Robux - Rp 80.000\n600 Robux - Rp 97.000\n700 Robux - Rp 114.000\n800 Robux - Rp 132.000\n900 Robux - Rp 151.000\n1000 Robux - Rp 160.000\n1500 Robux - Rp 245.000\n2000 Robux - Rp 310.000\n5000 Robux - Rp 775.000\n10000 Robux - Rp 1.500.000"}, "send": {"title": "Robux Send", "emoji": "send", "items": "100 Robux - Rp 15.500\n200 Robux - Rp 31.000\n300 Robux - Rp 46.500\n400 Robux - Rp 62.000\n500 Robux - Rp 73.000\n600 Robux - Rp 88.000\n700 Robux - Rp 108.000\n800 Robux - Rp 118.000\n900 Robux - Rp 133.000\n1000 Robux - Rp 145.000\n1500 Robux - Rp 218.000\n2000 Robux - Rp 290.000\n5000 Robux - Rp 725.000\n10000 Robux - Rp 1.450.000"}, "payout": {"title": "Robux Payout", "emoji": "payout", "items": "500 Robux - Rp 67.500\n1000 Robux - Rp 135.000\n1500 Robux - Rp 202.500\n2000 Robux - Rp 270.000\n5000 Robux - Rp 675.000\n10000 Robux - Rp 1.350.000\nMin Order 500 | Rate 135"}, "serverboost": {"title": "Server Boost", "emoji": "serverboost", "items": "1 BULAN\n2x Boost - Rp 25.000\n4x Boost - Rp 40.000\n6x Boost - Rp 55.000\n14x Boost - Rp 120.000\n3 BULAN\n2x Boost - Rp 35.000\n4x Boost - Rp 60.000\n6x Boost - Rp 85.000\n14x Boost - Rp 165.000\n20x Boost - Rp 200.000"}, "nitro": {"title": "Nitro Boost - Via Login", "emoji": "nitro", "items": "Nitro Boost 1 Bulan - HABIS\nNitro Boost 3 Bulan - Rp 35.000"}, "robloxplus": {"title": "Roblox Plus", "emoji": "robloxplus", "items": "Roblox Plus - Chat Admin Untuk Harga"}, "offsale": {"title": "Item Offsale", "emoji": "offsale", "items": "Evil Clown Mask - Rp 130.000\nDelinquent Demon - Rp 230.000\nDoggy Backpack - Rp 75.000\nFlaming Hot Chip Head - Rp 105.000\nSparkling Robux Shades - Rp 80.000\nKnife Crown - Rp 45.000\nPlasma Wings - Rp 370.000\nHorus Wings - Rp 420.000\nBubbler Headphones - Rp 3.500.000"}, "limited": {"title": "Item Limited 8-BIT", "emoji": "limited", "items": "Royal Crown - Rp 2.300.000\nHp Bar - Rp 850.000\nTabby Cat - Rp 750.000\nExtra - Rp 700.000\nCoin - Rp 700.000"}, "jasabot": {"title": "Jasa Buat Bot", "emoji": "jasabot", "items": "SIMPLE - Rp 25.000\nMEDIUM - Rp 50.000\nFULL - Rp 100.000\nPREMIUM - Rp 150.000\nSULTAN - Rp 250.000\nGOD - Rp 500.000"}, "jasasetup": {"title": "Jasa Setup DC", "emoji": "jasasetup", "items": "SIMPLE - Rp 25.000\nMEDIUM - Rp 50.000\nFULL - Rp 100.000\nPREMIUM - Rp 150.000\nSULTAN - Rp 250.000"}, "perbaikidc": {"title": "Perbaiki DC Dan Tambah Sistem", "emoji": "perbaikidc", "items": "Perbaiki Biasa - Rp 15.000\nPerbaiki Susah - Rp 50.000\nTambah Simple - Rp 15.000\nTambah Sedang - Rp 30.000\nTambah Banyak - Rp 50.000"}}
def load_pl():
    try:
        d = json.load(open(PL_FILE))
        if not isinstance(d, dict) or len(d) == 0:
            json.dump(PRICELIST_DEFAULT, open(PL_FILE, "w"), indent=2); return PRICELIST_DEFAULT
        return {k: {"title": v.get("title") or k.upper(), "emoji": v.get("emoji") if v.get("emoji") and "<" not in str(v.get("emoji")) and len(str(v.get("emoji"))) > 2 else k, "items": v.get("items") or "Barang baru - Rp 0"} for k, v in d.items() if isinstance(v, dict)}
    except:
        json.dump(PRICELIST_DEFAULT, open(PL_FILE, "w"), indent=2); return PRICELIST_DEFAULT
def save_pl(d):
    try: json.dump(d, open(PL_FILE, "w"), indent=2)
    except Exception as e: log_error("SAVE_PL", e)
def pl_lines(k):
    d = load_pl()
    if k not in d: return None, None
    return d, [l for l in d[k].get("items", "").split("\n") if l.strip()]
def pl_nama(line): return line.rsplit(" - ", 1)[0].strip().lower()
for f, default in [(PL_FILE, PRICELIST_DEFAULT), (CFG_FILE, CFG_DEFAULT), (PAY_FILE, PAY_DEFAULT), (STOCK_FILE, STOCK_DEFAULT), (PROMO_FILE, PROMO_DEFAULT)]:
    if not os.path.exists(f):
        try: json.dump(default, open(f, "w"), indent=2)
        except: pass
def cnt(f):
    try: return json.load(open(f))["count"]
    except: return 0
def save_cnt(f, n):
    try: json.dump({"count": n}, open(f, "w"))
    except: pass
def nxt(f):
    n = cnt(f) + 1; save_cnt(f, n); return n
def get_level_data(uid):
    d = jload(LEVEL_FILE, {}); return d.get(str(uid), {"xp": 0, "level": 1, "coins": 0, "daily": None, "orders": 0, "total_spent": 0})
def save_level_data(uid, data):
    d = jload(LEVEL_FILE, {}); d[str(uid)] = data; jsave(LEVEL_FILE, d); return data
def add_xp(uid, amount):
    d = get_level_data(uid); d["xp"] += amount; need = d["level"] * 100; leveled = False
    while d["xp"] >= need:
        d["xp"] -= need; d["level"] += 1; need = d["level"] * 100; leveled = True
    save_level_data(uid, d); return d, leveled
def get_coins(uid): return get_level_data(uid).get("coins", 0)
def add_coins(uid, n):
    d = get_level_data(uid); d["coins"] = d.get("coins", 0) + n; save_level_data(uid, d); return d["coins"]
def get_saldo(uid):
    d = jload(SALDO_FILE, {}); return int(d.get(str(uid), {}).get("saldo", 0))
def get_saldo_data(uid):
    d = jload(SALDO_FILE, {}); return d.get(str(uid), {"saldo": 0, "total_topup": 0, "total_spent": 0, "sultan": 0})
def _saldo_cur(d, uid):
    cur = d.get(str(uid), {"saldo": 0, "total_topup": 0, "total_spent": 0, "sultan": 0})
    if "sultan" not in cur: cur["sultan"] = int(cur.get("total_topup", 0))
    return cur
def add_saldo(uid, n):
    d = jload(SALDO_FILE, {}); cur = _saldo_cur(d, uid)
    cur["saldo"] = int(cur.get("saldo", 0)) + int(n)
    cur["total_topup"] = int(cur.get("total_topup", 0)) + int(n)
    cur["sultan"] = int(cur.get("sultan", 0)) + int(n)
    d[str(uid)] = cur; jsave(SALDO_FILE, d); return cur["saldo"]
def add_sultan(uid, n):
    d = jload(SALDO_FILE, {}); cur = _saldo_cur(d, uid)
    cur["sultan"] = int(cur.get("sultan", 0)) + int(n)
    d[str(uid)] = cur; jsave(SALDO_FILE, d); return cur["sultan"]
def remove_saldo(uid, n):
    d = jload(SALDO_FILE, {}); cur = _saldo_cur(d, uid)
    cur["saldo"] = max(0, int(cur.get("saldo", 0)) - int(n))
    cur["total_spent"] = int(cur.get("total_spent", 0)) + int(n)
    d[str(uid)] = cur; jsave(SALDO_FILE, d); return cur["saldo"]
def set_saldo(uid, n):
    d = jload(SALDO_FILE, {}); cur = _saldo_cur(d, uid)
    cur["saldo"] = int(n); d[str(uid)] = cur; jsave(SALDO_FILE, d); return cur["saldo"]
def get_afk(uid): return jload(AFK_FILE, {}).get(str(uid))
def set_afk(uid, reason):
    d = jload(AFK_FILE, {}); d[str(uid)] = {"reason": reason, "time": now_str()}; jsave(AFK_FILE, d)
def del_afk(uid):
    d = jload(AFK_FILE, {})
    if str(uid) in d: del d[str(uid)]; jsave(AFK_FILE, d)
def get_warns(uid): return jload(WARN_FILE, {}).get(str(uid), [])
def add_warn(uid, reason, by):
    d = jload(WARN_FILE, {}); lst = d.get(str(uid), []); lst.append({"reason": reason, "by": by, "time": now_str()}); d[str(uid)] = lst; jsave(WARN_FILE, d); return len(lst)
def is_blacklisted(uid): return str(uid) in jload(BLACKLIST_FILE, [])
def add_blacklist(uid):
    d = jload(BLACKLIST_FILE, [])
    if str(uid) not in d: d.append(str(uid)); jsave(BLACKLIST_FILE, d)
def remove_blacklist(uid):
    d = jload(BLACKLIST_FILE, [])
    if str(uid) in d: d.remove(str(uid)); jsave(BLACKLIST_FILE, d)
def add_order(uid, produk, nominal):
    d = jload(ORDER_FILE, []); d.append({"user": str(uid), "produk": produk, "nominal": nominal, "time": now_str(), "status": "done"}); jsave(ORDER_FILE, d); return len(d)
def get_orders(uid): return [o for o in jload(ORDER_FILE, []) if o["user"] == str(uid)]
def calc_price(base, disc): return int(base * (100 - disc) / 100)
def format_rp(n): return f"Rp {int(n):,}".replace(",", ".")
def parse_rp(s):
    try: return int(s.replace("Rp", "").replace("rp", "").replace(".", "").replace(",", "").replace(" ", "").strip())
    except: return 0
ticket_data = {}
music_queue = []
music_current = None
music_vc = None
async def music_play_next(ctx):
    global music_current, music_vc
    if not music_queue:
        music_current = None; return
    url, title = music_queue.pop(0); music_current = title
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{url}", download=False)
            audio_url = info['entries'][0]['url']
        source = discord.FFmpegPCMAudio(audio_url, before_options='-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', options='-vn')
        music_vc.play(source, after=lambda e: asyncio.run_coroutine_threadsafe(music_play_next(ctx), bot.loop))
        await ctx.send(f"{E('music')} Lagi muter: **{title}**")
    except Exception as e:
        print(e); await music_play_next(ctx)
def make_vouch_embed(num, buyer, produk, rating, ulasan, seller, tid):
    stars = E('rating') * max(1, min(5, rating))
    e = discord.Embed(title=f"{E('vouch')} Vouch #{num}", description=f"━━━━━━━━━━━━━━━━━━━━\n\n{E('buyer')} Pelanggan: {buyer}\n{E('produk')} Layanan Produk: {produk}\n{E('rating')} Ratting: {stars} ( {rating} / 5 )\n{E('vouch')} Ulasan: {ulasan}\n{E('admin')} Seller / Staff: {seller}\n{E('ticket')} ID Tiket: {tid}\n\n━━━━━━━━━━━━━━━━━━━━", color=PINK)
    if CFG("banner"): e.set_image(url=CFG("banner"))
    e.set_footer(text=f"{CFG('shop_name')} - Terima Kasih Sudah Percaya!"); return e
def make_rep_embed(num, buyer, produk, nominal, tgl):
    e = discord.Embed(title=f"{E('reputation')} PESANAN SELESAI - {CFG('shop_name')}", description=f"{E('ticket')} No Testi: MIPI-{num}\n{E('buyer')} Pembeli: {buyer}\n{E('produk')} Produk: {produk}\n{E('nominal')} Nominal: Rp {nominal}\n{E('tanggal')} Tanggal: {tgl}\n{E('done')} Status: Done", color=PINK)
    if CFG("banner"): e.set_image(url=CFG("banner"))
    e.set_footer(text=CFG("shop_name")); return e
def make_ticket_panel_layout():
    layout = discord.ui.LayoutView()
    try: container = discord.ui.Container(accent_color=PINK, spacing=discord.Spacing.small)
    except: container = discord.ui.Container(accent_color=PINK)
    container.add_item(discord.ui.TextDisplay(f"# **{E('ticket')} PUSAT TIKET - MIPI STORE**"))
    container.add_item(discord.ui.TextDisplay("Tiket ini digunakan khusus untuk melakukan pemesanan produk dan bantuan layanan transaksi resmi **MIPI STORE**."))
    try: container.add_item(discord.ui.Separator(spacing=discord.Spacing.small, divider=True))
    except: pass
    container.add_item(discord.ui.TextDisplay(f"{E('info')} *Klik tombol **Buka Tiket** di bawah untuk memulai pesanan Anda.*"))
    try: container.add_item(discord.ui.Separator(spacing=discord.Spacing.small, divider=True))
    except: pass
    container.add_item(discord.ui.ActionRow(TicketOpenButton()))
    layout.add_item(container); return layout
class TicketOpenButton(discord.ui.Button):
    def __init__(self): super().__init__(label="Buka Tiket", style=discord.ButtonStyle.secondary, emoji=PE('ticket'), custom_id="ticket_open_new")
    async def callback(self, i):
        try: await i.response.send_modal(TicketFormModal())
        except Exception as e: log_error("TICKET_OPEN", e)
def make_ticket_panel():
    return discord.Embed(title=f"{E('ticket')} PUSAT TIKET - MIPI STORE", description="Tiket ini digunakan khusus untuk melakukan pemesanan produk dan bantuan layanan transaksi resmi **MIPI STORE**.\n\n*Klik tombol **Buka Tiket** di bawah untuk memulai pesanan Anda.*", color=PINK)
def make_welcome_embed(member):
    e = discord.Embed(title=f"{E('welcome')} {CFG('welcome_text')}", description=f"Halo {member.mention}, selamat datang di {CFG('shop_name')}!\n\n{E('promo')} Robux Termurah dan Teraman!\n{E('nitro')} Nitro - Boost - Item Limited - Jasa Bot\n{E('vouch')} 100 persen Aman, Fast Respon, Banyak Testi!", color=PINK)
    if CFG("banner"): e.set_image(url=CFG("banner"))
    e.set_footer(text=f"{CFG('shop_name')} - Member ke-{member.guild.member_count}"); return e
def make_topsultan_embed():
    level_data = jload(LEVEL_FILE, {}); orders = jload(ORDER_FILE, []); saldo_data = jload(SALDO_FILE, {})
    totals = {}
    for uid, s in saldo_data.items():
        total = int(s.get("sultan", s.get("total_topup", 0)))
        if total > 0: totals[str(uid)] = total
    for uid, d in level_data.items():
        if str(uid) not in totals and int(d.get("total_spent", 0)) > 0:
            totals[str(uid)] = int(d.get("total_spent", 0))
    sorted_sultan = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:10]
    total_all = sum(totals.values()); total_tx = len(orders)
    if not sorted_sultan:
        desc = "━━━━━━━━━━━━━━━━━━━━\n\n**Belum Ada Sultan**\n> Jadilah Sultan pertama!\n\n"
    else:
        lines = []
        for idx, (uid, tot) in enumerate(sorted_sultan):
            medal = E('medali') if idx == 0 else f"{idx+1}."
            title = "LEGEND" if tot >= 5000000 else "SULTAN" if tot >= 1000000 else "VIP" if tot >= 500000 else "MEMBER"
            saldo = int(saldo_data.get(str(uid), {}).get("saldo", 0))
            lines.append(f"{medal} <@{uid}> - **Rp {tot:,}** - {E('sultan')} {title} | {E('saldo')} Saldo: Rp {saldo:,}".replace(",", "."))
        desc = "━━━━━━━━━━━━━━━━━━━━\n\n" + "\n".join(lines) + "\n\n"
    desc += f"{E('statistik')} **TOTAL ALL TIME**\n{E('saldo')} **Rp {total_all:,}**\n{E('ticket')} **{total_tx} Transaksi - {len(totals)} Sultan**\n\n{E('level')} **LEVEL**\nLEGEND - 5jt+\nSULTAN - 1jt+\n\n━━━━━━━━━━━━━━━━━━━━".replace(",", ".")
    e = discord.Embed(title=f"{E('sultan')} TOP SULTAN - HALL OF FAME", description=f"**{CFG('shop_name')} - LEGENDARY BUYERS**\n*Auto Update - Tidak pernah reset.*\n\n{desc}", color=GOLD)
    if CFG("banner"): e.set_image(url=CFG("banner"))
    e.set_footer(text=f"{CFG('shop_name')} - Top Sultan - Auto Update | {datetime.now().strftime('%m/%d/%y, %I:%M %p')}"); return e
async def update_topsultan_message():
    try:
        ch = bot.get_channel(TOP_SULTAN_CHANNEL_ID)
        if ch is None:
            try: ch = await bot.fetch_channel(TOP_SULTAN_CHANNEL_ID)
            except: return
        embed = make_topsultan_embed()
        data = jload(TOP_SULTAN_MSG_FILE, {}); msg_id = data.get("msg_id")
        if msg_id:
            try:
                msg = await ch.fetch_message(msg_id); await msg.edit(embed=embed); return
            except: pass
        async for old in ch.history(limit=50):
            if old.author == bot.user and old.embeds and "TOP SULTAN" in (old.embeds[0].title or ""):
                await old.edit(embed=embed); jsave(TOP_SULTAN_MSG_FILE, {"msg_id": old.id}); return
        msg = await ch.send(embed=embed); jsave(TOP_SULTAN_MSG_FILE, {"msg_id": msg.id})
    except Exception as e: log_error("UPDATE_TOPSULTAN", e)
def make_shop_status_embed():
    c = load_cfg(); is_open = c.get("shop_status", "open") == "open"
    if is_open:
        e = discord.Embed(title=f"{E('open')} STATUS SHOP - BUKA", description=f"**{c['shop_name']} SEDANG BUKA!**\n\n━━━━━━━━━━━━━━━━━━━━\n\n{E('open')} **STATUS:** **BUKA**\n{E('tanggal')} **JAM BUKA:** {c.get('open_time','08:00')} - {c.get('close_time','23:00')} WIB\n{E('loading')} **RESPON:** Fast Respon!\n\n{E('done')} **BISA ORDER SEKARANG!**\nKetik `!ticket` / klik tombol di `#ticket` buat order!\n\n━━━━━━━━━━━━━━━━━━━━", color=GREEN)
        e.set_footer(text=f"{c['shop_name']} - BUKA - Silahkan Order!")
    else:
        reason = c.get("status_reason", "")
        e = discord.Embed(title=f"{E('close')} STATUS SHOP - TUTUP", description=f"**{c['shop_name']} SEDANG TUTUP**\n\n━━━━━━━━━━━━━━━━━━━━\n\n{E('close')} **STATUS:** **TUTUP**\n{E('tanggal')} **BUKA LAGI:** Besok {c.get('open_time','08:00')} WIB\n{E('afk')} **RESPON:** Slow Respon / Besok Dibalas\n\n{f'{E(chr(39)+chr(39))}' if False else ''}{f'**ALASAN:** {reason}' + chr(10) + chr(10) if reason else ''}{E('error')} **BELUM BISA ORDER**\nTiket masih bisa dibuka, tapi diproses besok ya!\n\n━━━━━━━━━━━━━━━━━━━━", color=RED)
        e.set_footer(text=f"{c['shop_name']} - TUTUP - Buka Lagi Besok!")
    if CFG("banner"): e.set_image(url=CFG("banner"))
    return e
def make_operational_embed():
    c = load_cfg(); is_open = c.get("shop_status", "open") == "open"
    if is_open:
        e = discord.Embed(title=f"{E('tanggal')} OPERATIONAL TIME - MIPI STORE", description=f"**JADWAL OPERASIONAL HARI INI**\n\n━━━━━━━━━━━━━━━━━━━━\n\n{E('open')} **HARI INI: BUKA**\n**OPEN:** {c.get('open_time','08:00')} WIB\n**CLOSE:** {c.get('close_time','23:00')} WIB\n{E('done')} **STATUS:** Melayani Order!\n\n{E('produk')} **YANG DILAYANI:**\n> Robux Send / Vilog / Payout\n> Nitro - Boost - Item Limited\n> Jasa Bot & Setup DC\n\n{E('admin')} **Admin Online & Fast Respon!**\n\n━━━━━━━━━━━━━━━━━━━━", color=BLUE)
        e.set_footer(text=f"{c['shop_name']} - Buka {c.get('open_time','08:00')} - {c.get('close_time','23:00')} WIB - Gas Order!")
    else:
        reason = c.get("status_reason", "")
        e = discord.Embed(title=f"{E('afk')} OPERATIONAL TIME - TUTUP", description=f"**TOKO SEDANG ISTIRAHAT**\n\n━━━━━━━━━━━━━━━━━━━━\n\n{E('close')} **HARI INI: TUTUP**\n**BUKA LAGI:** Besok {c.get('open_time','08:00')} WIB\n{E('afk')} **STATUS:** Admin Istirahat\n\n{f'**ALASAN:** {reason}' + chr(10) + chr(10) if reason else ''}{E('info')} **YANG BISA DILAKUKAN:**\n> Liat-liat `!pricelist` dulu\n> Siapin list orderan besok\n> Buka tiket, biar besok langsung diproses!\n\n{E('loading')} **Mohon Bersabar Ya!**\n\n━━━━━━━━━━━━━━━━━━━━", color=DARK)
        e.set_footer(text=f"{c['shop_name']} - TUTUP - Buka Lagi Besok {c.get('open_time','08:00')} WIB")
    if CFG("banner"): e.set_image(url=CFG("banner"))
    return e
async def _update_channel_msg(channel_id, msg_file, embed):
    ch = bot.get_channel(channel_id)
    if ch is None:
        try: ch = await bot.fetch_channel(channel_id)
        except: return
    data = jload(msg_file, {}); msg_id = data.get("msg_id")
    if msg_id:
        try:
            msg = await ch.fetch_message(msg_id); await msg.edit(embed=embed, view=None); return
        except: pass
    async for old in ch.history(limit=50):
        if old.author == bot.user and old.embeds and (old.embeds[0].title or "") == (embed.title or ""):
            await old.edit(embed=embed, view=None); jsave(msg_file, {"msg_id": old.id}); return
    msg = await ch.send(embed=embed); jsave(msg_file, {"msg_id": msg.id})
async def send_status_to_both():
    try: await _update_channel_msg(STATUS_SHOP_CHANNEL_ID, STATUS_MSG_FILE, make_shop_status_embed())
    except Exception as e: log_error("SEND_STATUS", e)
    try: await _update_channel_msg(OPERATIONAL_CHANNEL_ID, OPERATIONAL_MSG_FILE, make_operational_embed())
    except Exception as e: log_error("SEND_OPERATIONAL", e)
def make_order_embed(): return discord.Embed(title=f"{E('order')} CARA ORDER - {CFG('shop_name')}", description="1. Buka Tiket\nKlik tombol Buka Tiket / ketik !ticket\n\n2. Isi Form\nIsi produk + jumlah yang mau dibeli\n\n3. Bayar\nKetik !pay buat liat pembayaran, TF, kirim bukti di tiket!\n\n4. Tunggu Diproses\nAdmin langsung proses!", color=PINK)
def make_pay_embed():
    p = load_pay()
    e = discord.Embed(title=f"{E('pay')} PEMBAYARAN - {CFG('shop_name')}", description=f"**Scan QRIS di bawah ini ya!**\n\n{E('qris')} **Nama QRIS:** {p['qris_name']}\n{E('bank')} **Pastikan nama penerima benar sebelum TF!**\n\n━━━━━━━━━━━━━━━━━━━━\n\n{E('error')} **PENTING - KALO NOMINAL LEBIH DARI 800K:**\n**Bagi 2 aja biar ga limit!**\n\nContoh:\n> Total **Rp 1.000.000** = **Rp 500.000 + Rp 500.000**\n> Total **Rp 1.600.000** = **Rp 800.000 + Rp 800.000**\n> Total **Rp 2.000.000** = **Rp 1.000.000 + Rp 1.000.000**\n\nKirim **2 bukti TF** di tiket ya!\n\n━━━━━━━━━━━━━━━━━━━━\n\n{E('done')} Abis TF, langsung kirim bukti di tiket!\n{E('error')} Jangan TF sebelum admin konfirmasi!", color=GREEN)
    if p.get("qris_url"): e.set_image(url=p["qris_url"])
    e.set_footer(text=f"{CFG('shop_name')} - Scan QRIS Di Bawah Ini!"); return e
def make_stock_embed():
    s = load_stock(); txt = "\n".join([f"{E(k)} {k.upper()} - {v} stok" for k, v in s.items()])
    e = discord.Embed(title=f"{E('stock')} STOCK - {CFG('shop_name')}", description=txt, color=BLUE)
    if CFG("banner"): e.set_image(url=CFG("banner"))
    return e
def make_promo_embed():
    promos = load_promo(); txt = "\n".join([f"{E('promo')} {p['code']} - Diskon {p['disc']} persen - {p['desc']}" for p in promos])
    return discord.Embed(title=f"{E('promo')} PROMO - {CFG('shop_name')}", description=txt, color=GOLD)
def make_help_embed(): return discord.Embed(title=f"{E('help')} HELP - {CFG('shop_name')}", description="BELANJA:\n!pricelist !pay !stock !promo !order !ticket !status !saldo\n\nMUSIK SPOTIFY:\n!play !skip !stop !queue !join\n\nLAINNYA:\n!daily !profile !info !ping !help\n\nADMIN:\n!panel !open !close !setjam !addstock !addpromo !warn !blacklist !clear !topsultan !addsultan !addsaldo !kurangisaldo !panelvouch\n!setticket !setvouch !setrep !ceknomor\n!tambahbarang !hapusbarang !ubahharga !listbarang", color=PINK)
def make_info_embed(guild): return discord.Embed(title=f"{E('info')} INFO SERVER - {guild.name}", description=f"Member: {guild.member_count}\nDibuat: {guild.created_at.strftime('%d/%m/%Y')}\nOwner: {guild.owner}\nToko: {CFG('shop_name')}\nTotal Tiket: {cnt(TICKET_FILE)}\nTotal Vouch: {cnt(VOUCH_FILE)}", color=BLUE)
def make_profile_embed(user):
    d = get_level_data(user.id); s = get_saldo_data(user.id)
    e = discord.Embed(title=f"{E('buyer')} PROFILE - {user.display_name}", description=f"{E('level')} Level: {d['level']}\nXP: {d['xp']} / {d['level']*100}\n{E('coins')} Coins: {d['coins']}\n{E('saldo')} Saldo: Rp {s.get('saldo',0):,}\nOrders: {d.get('orders', 0)}\nTotal Belanja: Rp {d.get('total_spent', 0):,}\nWarns: {len(get_warns(user.id))}".replace(",", "."), color=PURPLE)
    try: e.set_thumbnail(url=user.display_avatar.url)
    except: pass
    return e
def make_saldo_embed(user):
    s = get_saldo_data(user.id)
    e = discord.Embed(title=f"{E('saldo')} SALDO - {user.display_name}", description=f"━━━━━━━━━━━━━━━━━━━━\n\n{E('saldo')} **Saldo Sekarang:** Rp {s.get('saldo',0):,}\n{E('tambah')} **Total Topup:** Rp {s.get('total_topup',0):,}\n{E('hapus')} **Total Terpakai:** Rp {s.get('total_spent',0):,}\n{E('sultan')} **Total Sultan:** Rp {s.get('sultan', s.get('total_topup',0)):,}\n\n━━━━━━━━━━━━━━━━━━━━".replace(",", "."), color=GOLD)
    try: e.set_thumbnail(url=user.display_avatar.url)
    except: pass
    e.set_footer(text=f"{CFG('shop_name')} - Saldo bisa dipake buat order!"); return e
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound): return
    log_error("PREFIX", error)
    try: await ctx.send("Ada error, coba lagi ya!", delete_after=10)
    except: pass
@bot.event
async def on_member_join(member):
    try:
        if not CFG("welcome_on"): return
        ch = bot.get_channel(WELCOME_CHANNEL_ID)
        if ch is None:
            try: ch = await bot.fetch_channel(WELCOME_CHANNEL_ID)
            except: ch = None
        if ch: await ch.send(content=f"{E('welcome')} {member.mention} baru join!", embed=make_welcome_embed(member), view=WelcomeView())
        if CFG("dm_promo_on"):
            try:
                e = discord.Embed(title=f"{E('welcome')} Halo {member.display_name}! Selamat Datang di {CFG('shop_name')}!", description=f"{CFG('promo_text')}\n\n{E('promo')} Robux Send Mulai Rp 15.500!\nPayout Rate 135!\nNitro 3 Bulan Rp 35.000!", color=PINK)
                if CFG("banner"): e.set_image(url=CFG("banner"))
                await member.send(embed=e, view=WelcomeView())
            except: pass
        add_coins(member.id, CFG("join_reward"))
    except Exception as e: log_error("WELCOME", e)
@bot.event
async def on_message(msg):
    try:
        if msg.author.bot: return
        if is_blacklisted(msg.author.id): return
        d, leveled = add_xp(msg.author.id, random.randint(1, 5))
        if leveled:
            try: await msg.channel.send(f"{E('level')} {msg.author.mention} naik ke Level {d['level']}! +100 Coins!", delete_after=10)
            except: pass
            add_coins(msg.author.id, 100)
        afk = get_afk(msg.author.id)
        if afk:
            del_afk(msg.author.id); await msg.channel.send(f"{E('welcome')} Welcome back {msg.author.mention}! AFK dimatikan.", delete_after=5)
        for u in msg.mentions:
            a = get_afk(u.id)
            if a: await msg.channel.send(f"{E('afk')} {u.mention} lagi AFK: {a['reason']} - {a['time']}", delete_after=10)
        await bot.process_commands(msg)
    except Exception as e: log_error("ON_MESSAGE", e)
@bot.event
async def on_member_remove(member):
    try:
        ch = bot.get_channel(WELCOME_CHANNEL_ID)
        if ch: await ch.send(f"{E('welcome')} {member.display_name} keluar dari server. Bye bye!", delete_after=30)
    except: pass
# ===== BAGIAN 1 SELESAI =====
class WelcomeView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Lihat Pricelist", style=discord.ButtonStyle.primary, emoji=PE('pricelist'), custom_id="welcome_pricelist")
    async def p(self, i, b):
        try:
            lay = make_pricelist_layout()
            if lay: await i.response.send_message(view=lay, ephemeral=True)
            else: await i.response.send_message(embed=make_pricelist_fallback(), view=PricelistFallbackView(), ephemeral=True)
        except: pass
    @discord.ui.button(label="Buka Tiket / Order", style=discord.ButtonStyle.success, emoji=PE('ticket'), custom_id="welcome_ticket")
    async def t(self, i, b):
        try: await i.response.send_modal(TicketFormModal())
        except Exception as e: log_error("WELCOME_TICKET", e)
    @discord.ui.button(label="Lihat Pembayaran", style=discord.ButtonStyle.secondary, emoji=PE('pay'), custom_id="welcome_pay")
    async def pay(self, i, b):
        try: await i.response.send_message(embed=make_pay_embed(), view=PayView(), ephemeral=True)
        except: pass
    @discord.ui.button(label="Cara Order", style=discord.ButtonStyle.secondary, emoji=PE('order'), custom_id="welcome_order")
    async def o(self, i, b):
        try: await i.response.send_message(embed=make_order_embed(), ephemeral=True)
        except: pass
class PayView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Buka Tiket", style=discord.ButtonStyle.success, emoji=PE('ticket'), custom_id="pay_ticket")
    async def t(self, i, b):
        try: await i.response.send_modal(TicketFormModal())
        except: pass
    @discord.ui.button(label="Cara Order", style=discord.ButtonStyle.secondary, emoji=PE('order'), custom_id="pay_order")
    async def o(self, i, b):
        try: await i.response.send_message(embed=make_order_embed(), ephemeral=True)
        except: pass
class ReviewStarsView(discord.ui.View):
    def __init__(self, rep_num, produk, nominal):
        super().__init__(timeout=None); self.rep_num = rep_num; self.produk = produk; self.nominal = nominal
    @discord.ui.button(label="5 - Sempurna!", style=discord.ButtonStyle.success, emoji=PE('rating'), custom_id="rev_5")
    async def s5(self, i, b): await i.response.send_modal(ReviewUlasanModal(self.rep_num, self.produk, self.nominal, 5))
    @discord.ui.button(label="4 - Bagus", style=discord.ButtonStyle.primary, emoji=PE('rating'), custom_id="rev_4")
    async def s4(self, i, b): await i.response.send_modal(ReviewUlasanModal(self.rep_num, self.produk, self.nominal, 4))
    @discord.ui.button(label="3 - Lumayan", style=discord.ButtonStyle.secondary, emoji=PE('rating'), custom_id="rev_3")
    async def do3(self, i, b): await i.response.send_modal(ReviewUlasanModal(self.rep_num, self.produk, self.nominal, 3))
    @discord.ui.button(label="1-2 - Kurang", style=discord.ButtonStyle.danger, emoji=PE('rating'), custom_id="rev_low")
    async def slow(self, i, b): await i.response.send_modal(ReviewUlasanModal(self.rep_num, self.produk, self.nominal, 2))
class ReviewUlasanModal(discord.ui.Modal, title="Kasih Ulasan Yuk!"):
    def __init__(self, rep_num, produk, nominal, rating):
        super().__init__(); self.rep_num = rep_num; self.produk = produk; self.nominal = nominal; self.rating = rating
        self.ulasan = discord.ui.TextInput(label="Ulasan Kamu", placeholder="Contoh: Fast banget, admin ramah!", required=True, max_length=200); self.add_item(self.ulasan)
    async def on_submit(self, i):
        try:
            num = nxt(VOUCH_FILE); e = make_vouch_embed(num, i.user.mention, self.produk, self.rating, self.ulasan.value, "Rafii", f"#MIPI-{self.rep_num}")
            ch = bot.get_channel(VOUCH_CHANNEL_ID)
            if ch is None:
                try: ch = await bot.fetch_channel(VOUCH_CHANNEL_ID)
                except: ch = None
            if ch:
                await ch.send(embed=e); await i.response.send_message(f"Makasih udah kasih rating {self.rating}! Vouch ke-post di <#{VOUCH_CHANNEL_ID}>! +50 Coins!", ephemeral=True)
            else:
                await i.response.send_message(f"ERROR: Channel vouch ID {VOUCH_CHANNEL_ID} gak ketemu!", ephemeral=True); return
            add_coins(i.user.id, 50)
        except Exception as e: log_error("REVIEW_MODAL", e)
async def send_dm_review(user_id, rep_num, produk, nominal):
    try:
        if not CFG("dm_review_on"): return
        user = bot.get_user(user_id)
        if user is None:
            try: user = await bot.fetch_user(user_id)
            except: return
        e = discord.Embed(title="Pesanan Kamu Selesai! Kasih Rating Yuk!", description=f"Pesanan {produk} (Rp {nominal}) udah selesai!\n\nKlik bintang di bawah!", color=PINK)
        if CFG("banner"): e.set_image(url=CFG("banner"))
        await user.send(embed=e, view=ReviewStarsView(rep_num, produk, nominal))
    except Exception as e: log_error("DM_REVIEW", e)
class TicketFormModal(discord.ui.Modal, title="Formulir Pemesanan Tiket"):
    jenis = discord.ui.TextInput(label="Jenis Produk", placeholder="Contoh: Nitro Boost", required=True, max_length=100)
    jumlah = discord.ui.TextInput(label="Jumlah Produk", placeholder="1", default="1", required=True, max_length=10)
    catatan = discord.ui.TextInput(label="Catatan Tambahan", placeholder="Tuliskan catatan jika ada...", required=False, style=discord.TextStyle.paragraph, max_length=1000)
    async def on_submit(self, i):
        try: await create_ticket_new(i, self.jenis.value, self.jumlah.value, self.catatan.value)
        except Exception as e: log_error("TICKET_MODAL", e)
class TicketView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Buka Tiket", style=discord.ButtonStyle.secondary, emoji=PE('ticket'), custom_id="ticket_open_new")
    async def open_ticket(self, i, b):
        try: await i.response.send_modal(TicketFormModal())
        except Exception as e: log_error("TICKET_OPEN", e)
class DoneModal(discord.ui.Modal, title="Pesanan Selesai - Reputation"):
    produk = discord.ui.TextInput(label="Produk", placeholder="Contoh: Payout (20Kx)", required=True, max_length=100)
    nominal = discord.ui.TextInput(label="Nominal", placeholder="Contoh: 2300000", required=True, max_length=50)
    link_foto = discord.ui.TextInput(label="Link Foto Bukti", placeholder="Paste link foto bukti disini", required=True, max_length=500)
    async def on_submit(self, i):
        try:
            await i.response.defer(ephemeral=False); data = ticket_data.get(i.channel.id)
            if not data: return await i.followup.send("Data ticket gak ketemu!", ephemeral=True)
            raw = self.nominal.value.replace("Rp", "").replace("rp", "").replace(".", "").replace(",", "").replace(" ", "").strip()
            try: nominal_str = f"{int(raw):,}".replace(",", ".")
            except: nominal_str = self.nominal.value
            data["rep_produk"] = self.produk.value; data["rep_nominal"] = nominal_str; data["rep_link_foto"] = self.link_foto.value.strip()
            await i.followup.send(f"Produk: {self.produk.value}\nNominal: {nominal_str}\nLangsung kirim reputation + DM review!", ephemeral=False)
            await send_reputation_and_close(i.channel, i.user, [], link_foto=data["rep_link_foto"])
        except Exception as e: log_error("DONE_MODAL", e)
async def send_reputation_and_close(channel, closer, attachments, link_foto=""):
    try:
        data = ticket_data.get(channel.id)
        if not data: return
        rep_num = nxt(REP_FILE); tgl = datetime.now().strftime("%m/%d/%y")
        e = make_rep_embed(rep_num, f"<@{data['user']}>", data.get("rep_produk", data['jenis']), data.get("rep_nominal", "0"), tgl)
        if link_foto: e.set_image(url=link_foto)
        rep_ch = bot.get_channel(REPUTATION_CHANNEL_ID)
        if rep_ch is None:
            try: rep_ch = await bot.fetch_channel(REPUTATION_CHANNEL_ID)
            except: rep_ch = None
        if rep_ch: await rep_ch.send(embed=e)
        await send_dm_review(data['user'], rep_num, data.get("rep_produk", data['jenis']), data.get("rep_nominal", "0"))
        nominal_int = parse_rp(data.get("rep_nominal", "0"))
        add_order(data['user'], data.get("rep_produk", data['jenis']), nominal_int)
        add_sultan(data['user'], nominal_int)
        d = get_level_data(data['user']); d["orders"] = d.get("orders", 0) + 1; d["total_spent"] = d.get("total_spent", 0) + nominal_int; save_level_data(data['user'], d); add_coins(data['user'], 100)
        await update_topsultan_message()
        now = datetime.now(); dur = now - data["created"]; jam = int(dur.total_seconds() // 3600); menit = int((dur.total_seconds() % 3600) // 60)
        log_ch = bot.get_channel(LOG_CHANNEL_ID)
        if log_ch is None:
            try: log_ch = await bot.fetch_channel(LOG_CHANNEL_ID)
            except: log_ch = None
        if log_ch:
            le = discord.Embed(title=f"LOG TIKET - MIPI-{data['num']}", color=BLUE)
            le.add_field(name="Pelanggan", value=f"<@{data['user']}>", inline=False); le.add_field(name="Ditutup Oleh", value=f"{closer.mention}", inline=False); le.add_field(name="Waktu Dibuat", value=data["created"].strftime("%B %d, %Y at %I:%M %p"), inline=False); le.add_field(name="Waktu Ditutup", value=now.strftime("%B %d, %Y at %I:%M %p"), inline=False); le.add_field(name="Durasi", value=f"{jam} Jam {menit} Menit", inline=False); le.add_field(name="Produk", value=f"{data.get('rep_produk', data['jenis'])}", inline=False); le.add_field(name="Jumlah", value=f"{data['jumlah']}", inline=False); le.add_field(name="Total", value=f"Rp {data.get('rep_nominal', '0')}", inline=False); le.add_field(name="Catatan", value=f"{data['catatan'] or '-'}", inline=False)
            await log_ch.send(embed=le)
        await channel.send(f"Reputation MIPI-{rep_num} terkirim! Tiket ditutup dalam 5 detik..."); await asyncio.sleep(5)
        try: await channel.delete()
        except: pass
    except Exception as e: log_error("SEND_REP_CLOSE", e)
async def close_ticket_logic(i, data):
    try:
        try:
            if not i.response.is_done(): await i.response.defer(ephemeral=True)
        except: pass
        now = datetime.now(); dur = now - data["created"]; jam = int(dur.total_seconds() // 3600); menit = int((dur.total_seconds() % 3600) // 60)
        log_ch = bot.get_channel(LOG_CHANNEL_ID)
        if log_ch is None:
            try: log_ch = await bot.fetch_channel(LOG_CHANNEL_ID)
            except: log_ch = None
        if log_ch:
            e = discord.Embed(title=f"LOG TIKET - MIPI-{data['num']}", color=BLUE)
            e.add_field(name="Pelanggan", value=f"<@{data['user']}>", inline=False); e.add_field(name="Ditutup Oleh", value=f"{i.user.mention}", inline=False); e.add_field(name="Waktu Dibuat", value=data["created"].strftime("%B %d, %Y at %I:%M %p"), inline=False); e.add_field(name="Waktu Ditutup", value=now.strftime("%B %d, %Y at %I:%M %p"), inline=False); e.add_field(name="Durasi", value=f"{jam} Jam {menit} Menit", inline=False); e.add_field(name="Produk", value=f"{data['jenis']}", inline=False); e.add_field(name="Jumlah", value=f"{data['jumlah']}", inline=False)
            await log_ch.send(embed=e)
        await i.channel.send("Tiket ditutup, menghapus channel dalam 5 detik..."); await asyncio.sleep(5)
        try: await i.channel.delete()
        except: pass
    except Exception as e: log_error("CLOSE_TICKET", e)
class TicketControlView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Tutup Tiket", style=discord.ButtonStyle.secondary, emoji=PE('close'), custom_id="ticket_close_new")
    async def close_ticket(self, i, b):
        try:
            data = ticket_data.get(i.channel.id)
            if not data: return await i.response.send_message("Data ticket gak ketemu!", ephemeral=True)
            if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
            await i.response.defer(ephemeral=True); await close_ticket_logic(i, data)
        except Exception as e: log_error("TICKET_CLOSE", e)
    @discord.ui.button(label="Klaim Tiket", style=discord.ButtonStyle.primary, emoji=PE('claim'), custom_id="ticket_claim_new")
    async def claim_ticket(self, i, b):
        try:
            data = ticket_data.get(i.channel.id)
            if not data: return await i.response.send_message("Data ticket gak ketemu!", ephemeral=True)
            if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
            if data.get("claimed_by"): return await i.response.send_message(f"Udah di klaim sama <@{data['claimed_by']}>!", ephemeral=True)
            data["claimed_by"] = i.user.id; b.label = f"Diklaim: {i.user.display_name}"; b.disabled = True
            await i.response.send_message(f"Ticket di klaim oleh {i.user.mention}!", ephemeral=False)
            try: await i.message.edit(view=self)
            except: pass
        except Exception as e: log_error("CLAIM", e)
    @discord.ui.button(label="Done", style=discord.ButtonStyle.success, emoji=PE('done'), custom_id="ticket_done_new")
    async def done_ticket(self, i, b):
        try:
            data = ticket_data.get(i.channel.id)
            if not data: return await i.response.send_message("Data ticket gak ketemu!", ephemeral=True)
            if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
            await i.response.send_modal(DoneModal())
        except Exception as e: log_error("DONE_BTN", e)
class CloseShopModal(discord.ui.Modal, title="Tutup Toko"):
    alasan = discord.ui.TextInput(label="Alasan Tutup (boleh kosong)", placeholder="Contoh: Admin istirahat, buka besok jam 8", required=False)
    async def on_submit(self, i):
        c = load_cfg(); c["shop_status"] = "closed"; c["status_reason"] = self.alasan.value; save_cfg(c)
        await i.response.send_message(f"{E('close')} Toko DITUTUP! Alasan: {self.alasan.value or '-'}", ephemeral=True)
        await send_status_to_both()
class ShopOpenCloseView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="BUKA TOKO", style=discord.ButtonStyle.success, emoji=PE('open'), custom_id="shop_open_btn")
    async def open_btn(self, i, b):
        if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
        c = load_cfg(); c["shop_status"] = "open"; c["status_reason"] = ""; save_cfg(c)
        await i.response.send_message(f"{E('open')} Toko DIBUKA! Status auto ke-update!", ephemeral=True)
        await send_status_to_both(); await update_topsultan_message()
    @discord.ui.button(label="TUTUP TOKO", style=discord.ButtonStyle.danger, emoji=PE('close'), custom_id="shop_close_btn")
    async def close_btn(self, i, b):
        if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
        await i.response.send_modal(CloseShopModal())
class SaldoUserSelect(discord.ui.UserSelect):
    def __init__(self, mode: str):
        super().__init__(placeholder="Pilih member yang mau di isi saldonya...", min_values=1, max_values=1, custom_id=f"saldo_select_{mode}")
        self.mode = mode
    async def callback(self, i):
        user = self.values[0]
        if self.mode == "add": await i.response.send_modal(AddSaldoModalSimple(user))
        else: await i.response.send_modal(RemoveSaldoModalSimple(user))
class SaldoView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Tambah Saldo (Pilih User)", style=discord.ButtonStyle.success, emoji=PE('saldo'), custom_id="saldo_add_btn_v2")
    async def add_btn(self, i, b):
        if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
        v = discord.ui.View(timeout=60); v.add_item(SaldoUserSelect("add"))
        await i.response.send_message("Pilih member yang mau ditambah saldonya:", view=v, ephemeral=True)
    @discord.ui.button(label="Kurangi Saldo (Pilih User)", style=discord.ButtonStyle.danger, emoji=PE('hapus'), custom_id="saldo_min_btn_v2")
    async def min_btn(self, i, b):
        if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
        v = discord.ui.View(timeout=60); v.add_item(SaldoUserSelect("min"))
        await i.response.send_message("Pilih member yang mau dikurangi saldonya:", view=v, ephemeral=True)
    @discord.ui.button(label="Cek Saldo", style=discord.ButtonStyle.primary, emoji=PE('info'), custom_id="saldo_cek_btn")
    async def cek_btn(self, i, b): await i.response.send_modal(CekSaldoModal())
class AddSaldoModalSimple(discord.ui.Modal, title="Tambah Saldo"):
    def __init__(self, user):
        super().__init__(); self.target = user
        self.jumlah = discord.ui.TextInput(label=f"Jumlah Saldo buat {user.display_name}", placeholder="Contoh: 100000", required=True); self.add_item(self.jumlah)
        self.alasan = discord.ui.TextInput(label="Alasan / Catatan", placeholder="Topup / Bonus", required=False); self.add_item(self.alasan)
    async def on_submit(self, i):
        total = add_saldo(self.target.id, int(self.jumlah.value))
        await i.response.send_message(f"{E('done')} Saldo {self.target.mention} ditambah Rp {int(self.jumlah.value):,}! Saldo sekarang Rp {total:,}! Top Sultan ke-update!".replace(",", "."), ephemeral=False)
        await update_topsultan_message()
class RemoveSaldoModalSimple(discord.ui.Modal, title="Kurangi Saldo"):
    def __init__(self, user):
        super().__init__(); self.target = user
        self.jumlah = discord.ui.TextInput(label=f"Jumlah yang dikurangi dari {user.display_name}", placeholder="Contoh: 50000", required=True); self.add_item(self.jumlah)
        self.alasan = discord.ui.TextInput(label="Alasan", placeholder="Belanja", required=False); self.add_item(self.alasan)
    async def on_submit(self, i):
        total = remove_saldo(self.target.id, int(self.jumlah.value))
        await i.response.send_message(f"{E('done')} Saldo {self.target.mention} dikurangi Rp {int(self.jumlah.value):,}! Sisa Rp {total:,}!".replace(",", "."), ephemeral=False)
        await update_topsultan_message()
class CekSaldoModal(discord.ui.Modal, title="Cek Saldo"):
    uid = discord.ui.TextInput(label="ID User (kosongin = saldo kamu)", placeholder="123456789012345678", required=False)
    async def on_submit(self, i):
        try:
            uid = int(self.uid.value.replace("<@", "").replace(">", "").replace("!", "").strip()) if self.uid.value.strip() else i.user.id
            user = bot.get_user(uid) or await bot.fetch_user(uid)
            await i.response.send_message(embed=make_saldo_embed(user), ephemeral=True)
        except: await i.response.send_message("User gak ketemu!", ephemeral=True)
class VouchPanelView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Kasih Vouch", style=discord.ButtonStyle.success, emoji=PE('vouch'), custom_id="vouch_panel_btn")
    async def vouch_btn(self, i, b): await i.response.send_modal(VouchSimpleModal())
class VouchSimpleModal(discord.ui.Modal, title="Kasih Vouch / Review"):
    produk = discord.ui.TextInput(label="Produk Yang Dibeli", placeholder="Contoh: Payout 1000 Robux", required=True, max_length=100)
    rating = discord.ui.TextInput(label="Bintang 1-5 (isi angka aja)", placeholder="Contoh: 5", required=True, max_length=1)
    ulasan = discord.ui.TextInput(label="Ulasan Kamu", placeholder="Contoh: Fast banget, admin ramah, aman!", required=True, style=discord.TextStyle.paragraph, max_length=200)
    async def on_submit(self, i):
        try:
            try: rate = int(self.rating.value)
            except: rate = 5
            rate = max(1, min(5, rate)); num = nxt(VOUCH_FILE)
            e = make_vouch_embed(num, i.user.mention, self.produk.value, rate, self.ulasan.value, "Rafii", f"#MIPI-{num}")
            ch = bot.get_channel(VOUCH_CHANNEL_ID)
            if ch is None:
                try: ch = await bot.fetch_channel(VOUCH_CHANNEL_ID)
                except: ch = None
            if ch:
                await ch.send(embed=e)
                await i.response.send_message(f"{E('done')} Makasih! Vouch lu udah ke-post di <#{VOUCH_CHANNEL_ID}>! +50 Coins!", ephemeral=True)
                add_coins(i.user.id, 50)
            else: await i.response.send_message("Channel vouch gak ketemu!", ephemeral=True)
        except Exception as e: log_error("VOUCH_SIMPLE", e)
async def create_ticket_new(i, jenis, jumlah, catatan):
    try:
        if is_blacklisted(i.user.id): return await i.response.send_message("Kamu di blacklist!", ephemeral=True)
        await i.response.defer(ephemeral=True); g = i.guild
        cat = bot.get_channel(TICKET_CATEGORY_ID)
        if cat is None:
            try: cat = await bot.fetch_channel(TICKET_CATEGORY_ID)
            except: cat = None
        if cat is None: cat = await g.create_category(CFG("ticket_category"))
        num = nxt(TICKET_FILE); ch = await g.create_text_channel(f"ticket-{num:03d}", category=cat)
        await ch.set_permissions(g.default_role, view_channel=False); await ch.set_permissions(i.user, view_channel=True, send_messages=True, read_message_history=True)
        ticket_data[ch.id] = {"num": num, "user": i.user.id, "jenis": jenis, "jumlah": jumlah, "catatan": catatan, "created": datetime.now(), "claimed_by": None}
        e = discord.Embed(title=f"{E('ticket')} Tiket MIPI-{num} - {CFG('shop_name')}", description=f"━━━━━━━━━━━━━━━━━━━━\n\n{E('welcome')} Halo {i.user.mention}, selamat datang!\n\nTerima kasih sudah order di **{CFG('shop_name')}**!\nStaff akan segera melayani kamu.\n\n{E('order')} **Detail Pesanan:**\n> {E('produk')} **Produk:** {jenis}\n> {E('nominal')} **Jumlah:** {jumlah}\n> {E('edit')} **Catatan:**\n> {catatan if catatan else '-'}\n\n{E('loading')} **Mohon ditunggu ya, jangan spam tag!**\n\n━━━━━━━━━━━━━━━━━━━━", color=PINK)
        if CFG("banner"): e.set_image(url=CFG("banner"))
        e.set_footer(text=f"Tiket ID: MIPI-{num} | Pembuat: {i.user.name}"); e.timestamp = datetime.now()
        await ch.send(content=f"{i.user.mention} membuka tiket!", embed=e, view=TicketControlView())
        await i.followup.send(f"Tiket kamu dibuat! {ch.mention}", ephemeral=True)
    except Exception as e: log_error("CREATE_TICKET", e)
class PricelistSelect(discord.ui.Select):
    def __init__(self):
        d = load_pl(); opts = [discord.SelectOption(label=v.get("title", k.upper())[:100], value=k, description="Klik buat liat harga", emoji=PE(v.get("emoji", k))) for k, v in d.items()]
        super().__init__(placeholder="Pilih Kategori Produk (Robux / Akun)", options=opts, custom_id="pl_select_v2")
    async def callback(self, i):
        try:
            d = load_pl()[self.values[0]]
            e = discord.Embed(title=f"{E(d.get('emoji', self.values[0]))} {d.get('title', '')} - {CFG('shop_name')}", description=f"{d.get('items', '')}\n\nHarga sewaktu-waktu dapat berubah mengikuti rate pasar.", color=DARK)
            if CFG("banner"): e.set_image(url=CFG("banner"))
            await i.response.send_message(embed=e, ephemeral=True)
        except Exception as e: log_error("PL_SELECT", e)
def make_pricelist_layout():
    try:
        text = f"{E('pricelist')} DAFTAR HARGA ROBUX - {CFG('shop_name')}\nSilakan pilih kategori produk pada menu dropdown di bawah:\nHarga sewaktu-waktu dapat berubah mengikuti rate pasar."
        layout = discord.ui.LayoutView()
        try: container = discord.ui.Container(accent_color=DARK, spacing=discord.Spacing.small)
        except: container = discord.ui.Container(accent_color=DARK)
        container.add_item(discord.ui.TextDisplay(text))
        if CFG("banner"): container.add_item(discord.ui.MediaGallery(discord.MediaGalleryItem(media=CFG("banner"))))
        container.add_item(discord.ui.ActionRow(PricelistSelect())); layout.add_item(container); return layout
    except Exception as e: log_error("PL_LAYOUT", e); return None
def make_pricelist_fallback():
    e = discord.Embed(title=f"{E('pricelist')} DAFTAR HARGA ROBUX - {CFG('shop_name')}", description="Silakan pilih kategori produk pada menu dropdown di bawah:", color=DARK)
    if CFG("banner"): e.set_image(url=CFG("banner"))
    return e
class PricelistFallbackView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None); self.add_item(PricelistSelect())
class GiveawayView(discord.ui.View):
    def __init__(self, gid): super().__init__(timeout=None); self.gid = gid
    @discord.ui.button(label="Ikut Giveaway", style=discord.ButtonStyle.success, emoji=PE('giveaway'), custom_id="give_join")
    async def join(self, i, b):
        try:
            d = jload(GIVE_FILE, {}); g = d.get(str(self.gid))
            if not g: return await i.response.send_message("Giveaway gak ketemu!", ephemeral=True)
            if i.user.id in g["joined"]: return await i.response.send_message("Udah join!", ephemeral=True)
            g["joined"].append(i.user.id); d[str(self.gid)] = g; jsave(GIVE_FILE, d)
            await i.response.send_message(f"Kamu join giveaway {g['prize']}! Total: {len(g['joined'])} orang!", ephemeral=True)
        except Exception as e: log_error("GIVE_JOIN", e)
def make_mega_panel_embed():
    c = load_cfg()
    return discord.Embed(title=f"{E('admin')} PANEL PENGATURAN - {c['shop_name']}", description=f"Halo Raf!\nSemua pengaturan ada di dropdown di bawah!\n\nSTATUS:\nBanner: ON | Welcome: {'ON' if c['welcome_on'] else 'OFF'}\nDM Promo: {'ON' if c['dm_promo_on'] else 'OFF'} | DM Review: {'ON' if c['dm_review_on'] else 'OFF'}\nToko: {c['shop_name']} | Shop: {c.get('shop_status','open').upper()} | Jam: {c.get('open_time','08:00')}-{c.get('close_time','23:00')}", color=PINK)
class AdminSelect(discord.ui.Select):
    def __init__(self, placeholder, pairs, custom_id):
        opts = [discord.SelectOption(label=label, value=value, emoji=PE(emoji)) for label, value, emoji in pairs]
        super().__init__(placeholder=placeholder, options=opts, custom_id=custom_id)
    async def callback(self, i):
        if not is_admin_ctx(i): return await i.response.send_message("Admin only!", ephemeral=True)
        a = self.values[0]
        try:
            if a == "edit_harga": await i.response.send_modal(EditHargaModal())
            elif a == "tambah_barang": await i.response.send_modal(TambahJualanModal())
            elif a == "hapus_barang": await i.response.send_modal(HapusBarangModal())
            elif a == "tambah_kategori": await i.response.send_modal(TambahKategoriModal())
            elif a == "hapus_kategori": await i.response.send_modal(HapusKategoriModal())
            elif a == "emoji_kategori": await i.response.send_modal(GantiEmojiKategoriModal())
            elif a == "reset_pl":
                json.dump(PRICELIST_DEFAULT, open(PL_FILE, "w"), indent=2); await i.response.send_message("Pricelist di reset!", ephemeral=True)
            elif a == "kirim_pl":
                await i.response.send_message("Pricelist dikirim!", ephemeral=True)
                lay = make_pricelist_layout()
                if lay: await i.channel.send(view=lay)
                else: await i.channel.send(embed=make_pricelist_fallback(), view=PricelistFallbackView())
            elif a == "kirim_ticket":
                await i.response.send_message("Ticket panel dikirim!", ephemeral=True)
                try: await i.channel.send(view=make_ticket_panel_layout())
                except: await i.channel.send(embed=make_ticket_panel(), view=TicketView())
            elif a == "kirim_pay":
                await i.response.send_message("Pay panel dikirim!", ephemeral=True); await i.channel.send(embed=make_pay_embed(), view=PayView())
            elif a == "kirim_order":
                await i.response.send_message("Cara order dikirim!", ephemeral=True); await i.channel.send(embed=make_order_embed(), view=WelcomeView())
            elif a == "kirim_sultan":
                await i.response.send_message("Top Sultan di-update!", ephemeral=True); await update_topsultan_message()
            elif a == "kirim_status":
                await i.response.send_message("Status dikirim!", ephemeral=True); await send_status_to_both()
            elif a == "welcome_test":
                await i.response.send_message("Welcome test dikirim!", ephemeral=True); await i.channel.send(embed=make_welcome_embed(i.user), view=WelcomeView())
            elif a == "reset_cfg":
                json.dump(CFG_DEFAULT, open(CFG_FILE, "w"), indent=2); await i.response.send_message("Config di reset!", ephemeral=True)
            elif a == "statistik":
                await i.response.send_message(f"Statistik {CFG('shop_name')}\nTotal Tiket: {cnt(TICKET_FILE)}\nTotal Vouch: {cnt(VOUCH_FILE)}\nTotal Reputation: {cnt(REP_FILE)}\nMember: {i.guild.member_count}", ephemeral=True)
            elif a == "buka_toko":
                c = load_cfg(); c["shop_status"] = "open"; c["status_reason"] = ""; save_cfg(c)
                await i.response.send_message(f"{E('open')} Toko DIBUKA!", ephemeral=True); await send_status_to_both()
            elif a == "tutup_toko": await i.response.send_modal(CloseShopModal())
            elif a == "add_saldo":
                v = discord.ui.View(timeout=60); v.add_item(SaldoUserSelect("add"))
                await i.response.send_message("Pilih member yang mau ditambah saldonya:", view=v, ephemeral=True)
            elif a == "min_saldo":
                v = discord.ui.View(timeout=60); v.add_item(SaldoUserSelect("min"))
                await i.response.send_message("Pilih member yang mau dikurangi saldonya:", view=v, ephemeral=True)
            elif a == "panel_saldo":
                await i.response.send_message(embed=discord.Embed(title=f"{E('saldo')} PANEL SALDO - MIPI STORE", description="Kelola saldo member di sini! Tinggal pilih user, gak usah pake ID!", color=GOLD), view=SaldoView(), ephemeral=True)
            elif a == "panel_vouch":
                await i.response.send_message(embed=discord.Embed(title=f"{E('vouch')} PANEL VOUCH", description="Kirim panel vouch ke channel ini!", color=GOLD), view=VouchPanelView(), ephemeral=True)
            elif a == "add_stock": await i.response.send_modal(AddStockModal())
            elif a == "add_promo": await i.response.send_modal(AddPromoModal())
            elif a == "broadcast": await i.response.send_modal(BroadcastModal())
            elif a == "blacklist": await i.response.send_modal(BlacklistModal())
            elif a == "warn": await i.response.send_modal(WarnModal())
            elif a == "coins": await i.response.send_modal(GiveCoinsModal())
            elif a == "banner": await i.response.send_modal(GantiBannerModal())
            elif a == "nama_toko": await i.response.send_modal(GantiNamaTokoModal())
            elif a == "teks_welcome": await i.response.send_modal(GantiWelcomeModal())
            elif a == "teks_promo": await i.response.send_modal(GantiPromoModal())
            elif a == "toggle_welcome":
                c = load_cfg(); c["welcome_on"] = not c["welcome_on"]; save_cfg(c); await i.response.send_message(f"Welcome: {'ON' if c['welcome_on'] else 'OFF'}", ephemeral=True)
            elif a == "toggle_dm_promo":
                c = load_cfg(); c["dm_promo_on"] = not c["dm_promo_on"]; save_cfg(c); await i.response.send_message(f"DM Promo: {'ON' if c['dm_promo_on'] else 'OFF'}", ephemeral=True)
            elif a == "toggle_dm_review":
                c = load_cfg(); c["dm_review_on"] = not c["dm_review_on"]; save_cfg(c); await i.response.send_message(f"DM Review: {'ON' if c['dm_review_on'] else 'OFF'}", ephemeral=True)
            elif a == "maintenance":
                c = load_cfg(); c["maintenance"] = not c.get("maintenance", False); save_cfg(c); await i.response.send_message(f"Maintenance: {'ON' if c['maintenance'] else 'OFF'}", ephemeral=True)
            elif a == "pay_dana": await i.response.send_modal(GantiPayModal("dana", "DANA"))
            elif a == "pay_ovo": await i.response.send_modal(GantiPayModal("ovo", "OVO"))
            elif a == "pay_gopay": await i.response.send_modal(GantiPayModal("gopay", "GOPAY"))
            elif a == "pay_qris": await i.response.send_modal(GantiPayModal("qris_url", "QRIS Link Gambar"))
            elif a == "pay_bank": await i.response.send_modal(GantiPayModal("bank", "Bank"))
            elif a == "set_nomor": await i.response.send_modal(SetNomorModal())
        except Exception as e: log_error("ADMIN_SELECT", e)
class MegaPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(AdminSelect("Pricelist & Panel...", [
            ("Edit Harga", "edit_harga", "edit"), ("Tambah Barang", "tambah_barang", "tambah"),
            ("Hapus Barang", "hapus_barang", "hapus"), ("Tambah Kategori", "tambah_kategori", "stock"),
            ("Hapus Kategori", "hapus_kategori", "hapus"), ("Ganti Emoji Kategori", "emoji_kategori", "edit"),
            ("Reset Pricelist", "reset_pl", "reset"), ("Kirim Pricelist", "kirim_pl", "pricelist"),
            ("Kirim Ticket Panel", "kirim_ticket", "ticket"), ("Kirim Pay Panel", "kirim_pay", "pay"),
            ("Kirim Cara Order", "kirim_order", "order"), ("Kirim Top Sultan", "kirim_sultan", "sultan"),
            ("Kirim Status Shop", "kirim_status", "open"), ("Kirim Welcome Test", "welcome_test", "welcome"),
            ("Atur Nomor Tiket/Vouch/Rep", "set_nomor", "ticket"),
            ("Reset Config", "reset_cfg", "reset"), ("Lihat Statistik", "statistik", "statistik"),
        ], "admin_select_1"))
        self.add_item(AdminSelect("Toko, Saldo & Member...", [
            ("Buka Toko", "buka_toko", "open"), ("Tutup Toko", "tutup_toko", "close"),
            ("Add Saldo", "add_saldo", "saldo"), ("Kurangi Saldo", "min_saldo", "hapus"),
            ("Panel Saldo", "panel_saldo", "saldo"), ("Panel Vouch", "panel_vouch", "vouch"),
            ("Tambah Stock", "add_stock", "stock"), ("Tambah Promo", "add_promo", "promo"),
            ("Broadcast Promo", "broadcast", "broadcast"), ("Blacklist User", "blacklist", "blacklist"),
            ("Warn User", "warn", "warn"), ("Kasih Coins", "coins", "coins"),
            ("Ganti Banner", "banner", "banner"), ("Ganti Nama Toko", "nama_toko", "toko"),
            ("Ganti Teks Welcome", "teks_welcome", "edit"), ("Ganti Teks Promo", "teks_promo", "edit"),
            ("Toggle Welcome", "toggle_welcome", "welcome"), ("Toggle DM Promo", "toggle_dm_promo", "broadcast"),
            ("Toggle DM Review", "toggle_dm_review", "vouch"), ("Maintenance ON/OFF", "maintenance", "maintenance"),
            ("Ganti DANA", "pay_dana", "dana"), ("Ganti OVO", "pay_ovo", "ovo"),
            ("Ganti GOPAY", "pay_gopay", "gopay"), ("Ganti QRIS", "pay_qris", "qris"),
            ("Ganti Bank", "pay_bank", "bank"),
        ], "admin_select_2"))
MegaPanelView2 = MegaPanelView
class SetNomorModal(discord.ui.Modal, title="Atur Nomor"):
    jenis = discord.ui.TextInput(label="Jenis: tiket / vouch / rep", placeholder="tiket", required=True)
    nomor = discord.ui.TextInput(label="Nomor Sekarang", placeholder="Contoh: 10, berikutnya 011", required=True)
    async def on_submit(self, i):
        try:
            n = int(self.nomor.value); j = self.jenis.value.lower().strip()
            if j == "tiket":
                save_cnt(TICKET_FILE, n); await i.response.send_message(f"{E('ticket')} Berikutnya ticket-{n + 1:03d}", ephemeral=True)
            elif j == "vouch":
                save_cnt(VOUCH_FILE, n); await i.response.send_message(f"{E('vouch')} Berikutnya Vouch #{n + 1}", ephemeral=True)
            elif j == "rep":
                save_cnt(REP_FILE, n); await i.response.send_message(f"{E('reputation')} Berikutnya MIPI-{n + 1}", ephemeral=True)
            else: await i.response.send_message("Jenisnya isi tiket / vouch / rep aja!", ephemeral=True)
        except Exception as e: log_error("SET_NOMOR", e)
class EditHargaModal(discord.ui.Modal, title="Edit Harga"):
    kategori = discord.ui.TextInput(label="Kategori", placeholder="vilog / send / payout / dll", required=True)
    nama = discord.ui.TextInput(label="Nama Item", placeholder="Contoh: 100 Robux", required=True)
    harga = discord.ui.TextInput(label="Harga Baru", placeholder="Contoh: Rp 14.000", required=True)
    async def on_submit(self, i):
        try:
            k = self.kategori.value.lower(); d, lines = pl_lines(k)
            if d is None: return await i.response.send_message("Kategori gak ketemu!", ephemeral=True)
            if not any(pl_nama(l) == self.nama.value.strip().lower() for l in lines):
                return await i.response.send_message(f"{self.nama.value} gak ketemu di {k}!", ephemeral=True)
            d[k]["items"] = "\n".join([f"{self.nama.value} - {self.harga.value}" if pl_nama(l) == self.nama.value.strip().lower() else l for l in lines]); save_pl(d)
            await i.response.send_message(f"{self.nama.value} di {k} jadi {self.harga.value}!", ephemeral=True)
        except Exception as e: log_error("EDIT_HARGA", e)
class TambahJualanModal(discord.ui.Modal, title="Tambah Barang"):
    kategori = discord.ui.TextInput(label="Kategori", placeholder="vilog / send / dll", required=True)
    nama = discord.ui.TextInput(label="Nama Barang", placeholder="Contoh: 2000 Robux", required=True)
    harga = discord.ui.TextInput(label="Harga", placeholder="Contoh: Rp 260.000", required=True)
    async def on_submit(self, i):
        try:
            k = self.kategori.value.lower(); d, lines = pl_lines(k)
            if d is None: return await i.response.send_message("Kategori gak ketemu!", ephemeral=True)
            if any(pl_nama(l) == self.nama.value.strip().lower() for l in lines):
                return await i.response.send_message(f"{self.nama.value} udah ada di {k}, pakai Edit Harga!", ephemeral=True)
            lines.append(f"{self.nama.value} - {self.harga.value}"); d[k]["items"] = "\n".join(lines); save_pl(d)
            await i.response.send_message(f"Tambah {self.nama.value} - {self.harga.value} ke {k}!", ephemeral=True)
        except Exception as e: log_error("TAMBAH", e)
class HapusBarangModal(discord.ui.Modal, title="Hapus Barang"):
    kategori = discord.ui.TextInput(label="Kategori", placeholder="vilog / send / dll", required=True)
    nama = discord.ui.TextInput(label="Nama Barang", placeholder="Contoh: 100 Robux", required=True)
    async def on_submit(self, i):
        try:
            k = self.kategori.value.lower(); d, lines = pl_lines(k)
            if d is None: return await i.response.send_message("Kategori gak ketemu!", ephemeral=True)
            baru = [l for l in lines if pl_nama(l) != self.nama.value.strip().lower()]
            if len(baru) == len(lines): return await i.response.send_message(f"{self.nama.value} gak ketemu di {k}!", ephemeral=True)
            d[k]["items"] = "\n".join(baru); save_pl(d)
            await i.response.send_message(f"{E('done')} {self.nama.value} dihapus dari {k}, gak muncul lagi di panel!", ephemeral=True)
        except Exception as e: log_error("HAPUS_BARANG", e)
class TambahKategoriModal(discord.ui.Modal, title="Tambah Kategori Baru"):
    nama = discord.ui.TextInput(label="Nama Kategori", placeholder="Contoh: akun", required=True)
    emoji_key = discord.ui.TextInput(label="Key Emoji di emojis.py", placeholder="Contoh: vilog / nitro / stock", required=True)
    judul = discord.ui.TextInput(label="Judul Tampil", placeholder="Contoh: AKUN ROBLOX", required=True)
    async def on_submit(self, i):
        try:
            d = load_pl(); k = self.nama.value.lower().replace(" ", "_")
            d[k] = {"title": self.judul.value, "emoji": self.emoji_key.value.strip().lower(), "items": "Barang baru - Rp 0"}; save_pl(d)
            await i.response.send_message(f"Kategori {self.judul.value} berhasil dibuat!", ephemeral=True)
        except Exception as e: log_error("TAMBAH_KAT", e)
class HapusKategoriModal(discord.ui.Modal, title="Hapus Kategori"):
    kategori = discord.ui.TextInput(label="Kategori yang mau dihapus", placeholder="Contoh: vilog", required=True)
    async def on_submit(self, i):
        try:
            d = load_pl(); k = self.kategori.value.lower()
            if k in d: del d[k]; save_pl(d); await i.response.send_message(f"Kategori {k} dihapus!", ephemeral=True)
            else: await i.response.send_message("Kategori gak ketemu!", ephemeral=True)
        except Exception as e: log_error("HAPUS_KAT", e)
class GantiBannerModal(discord.ui.Modal, title="Ganti Banner"):
    link = discord.ui.TextInput(label="Link Banner Baru", placeholder="Paste link gambar disini", required=True, max_length=500)
    async def on_submit(self, i):
        try: c = load_cfg(); c["banner"] = self.link.value.strip(); save_cfg(c); await i.response.send_message("Banner diganti!", ephemeral=True)
        except Exception as e: log_error("BANNER", e)
class GantiNamaTokoModal(discord.ui.Modal, title="Ganti Nama Toko"):
    nama = discord.ui.TextInput(label="Nama Toko Baru", placeholder="Contoh: MIPI STORE", required=True)
    async def on_submit(self, i):
        try: c = load_cfg(); c["shop_name"] = self.nama.value.strip(); save_cfg(c); await i.response.send_message(f"Nama toko jadi {self.nama.value}!", ephemeral=True)
        except Exception as e: log_error("NAMA_TOKO", e)
class GantiWelcomeModal(discord.ui.Modal, title="Ganti Teks Welcome"):
    teks = discord.ui.TextInput(label="Teks Welcome Baru", placeholder="Contoh: Selamat Datang di MIPI STORE!", required=True)
    async def on_submit(self, i):
        try: c = load_cfg(); c["welcome_text"] = self.teks.value; save_cfg(c); await i.response.send_message("Teks welcome diganti!", ephemeral=True)
        except Exception as e: log_error("WELCOME_TXT", e)
class GantiPromoModal(discord.ui.Modal, title="Ganti Teks Promo DM"):
    teks = discord.ui.TextInput(label="Teks Promo Baru", placeholder="Contoh: Lagi cari Robux murah?", required=True, style=discord.TextStyle.paragraph)
    async def on_submit(self, i):
        try: c = load_cfg(); c["promo_text"] = self.teks.value; save_cfg(c); await i.response.send_message("Teks promo diganti!", ephemeral=True)
        except Exception as e: log_error("PROMO_TXT", e)
class GantiEmojiKategoriModal(discord.ui.Modal, title="Ganti Emoji Kategori"):
    kategori = discord.ui.TextInput(label="Kategori", placeholder="vilog / send / dll", required=True)
    emoji_key = discord.ui.TextInput(label="Key Emoji di emojis.py", placeholder="Contoh: nitro / vilog / stock", required=True)
    async def on_submit(self, i):
        try:
            d = load_pl(); k = self.kategori.value.lower()
            if k in d: d[k]["emoji"] = self.emoji_key.value.strip().lower(); save_pl(d); await i.response.send_message(f"Emoji {k} diganti jadi {E(d[k]['emoji'])}!", ephemeral=True)
            else: await i.response.send_message("Kategori gak ketemu!", ephemeral=True)
        except Exception as e: log_error("EMOJI_KAT", e)
class GantiPayModal(discord.ui.Modal, title="Ganti Pembayaran"):
    def __init__(self, key: str, label: str):
        super().__init__(); self.key = key; self.val = discord.ui.TextInput(label=f"{label} Baru", placeholder="Isi nomor / link baru", required=True, max_length=500); self.add_item(self.val)
    async def on_submit(self, i):
        try: d = load_pay(); d[self.key] = self.val.value.strip(); save_pay(d); await i.response.send_message(f"{self.key} diganti jadi {self.val.value}!", ephemeral=True)
        except Exception as e: log_error("PAY_MODAL", e)
class AddStockModal(discord.ui.Modal, title="Tambah Stock"):
    kategori = discord.ui.TextInput(label="Kategori", placeholder="vilog / send / dll", required=True)
    jumlah = discord.ui.TextInput(label="Jumlah Stock", placeholder="Contoh: 1000", required=True)
    async def on_submit(self, i):
        try: n = int(self.jumlah.value); total = add_stock(self.kategori.value.lower(), n); await i.response.send_message(f"Stock {self.kategori.value} sekarang {total}!", ephemeral=True)
        except Exception as e: log_error("ADDSTOCK", e)
class AddPromoModal(discord.ui.Modal, title="Tambah Promo"):
    code = discord.ui.TextInput(label="Kode Promo", placeholder="Contoh: GACOR20", required=True)
    disc = discord.ui.TextInput(label="Diskon persen", placeholder="Contoh: 20", required=True)
    desc = discord.ui.TextInput(label="Deskripsi", placeholder="Diskon 20 persen All Item", required=True)
    async def on_submit(self, i):
        try: d = load_promo(); d.append({"code": self.code.value.upper(), "disc": int(self.disc.value), "desc": self.desc.value, "active": True}); save_promo(d); await i.response.send_message(f"Promo {self.code.value} dibuat!", ephemeral=True)
        except Exception as e: log_error("ADDPROMO", e)
class BroadcastModal(discord.ui.Modal, title="Broadcast"):
    pesan = discord.ui.TextInput(label="Pesan Broadcast", placeholder="Contoh: Promo hari ini!", required=True, style=discord.TextStyle.paragraph)
    async def on_submit(self, i):
        try: await i.response.send_message("Broadcast dikirim ke channel ini!", ephemeral=True); await i.channel.send(embed=discord.Embed(title=f"{E('broadcast')} PENGUMUMAN - {CFG('shop_name')}", description=self.pesan.value, color=GOLD))
        except Exception as e: log_error("BROADCAST", e)
class BlacklistModal(discord.ui.Modal, title="Blacklist User"):
    uid = discord.ui.TextInput(label="ID User", placeholder="123456789012345678", required=True)
    alasan = discord.ui.TextInput(label="Alasan", placeholder="Penipu", required=True)
    async def on_submit(self, i):
        try: add_blacklist(self.uid.value); await i.response.send_message(f"<@{self.uid.value}> di blacklist! Alasan: {self.alasan.value}", ephemeral=True)
        except Exception as e: log_error("BLACKLIST", e)
class WarnModal(discord.ui.Modal, title="Warn User"):
    uid = discord.ui.TextInput(label="ID User", placeholder="123456789012345678", required=True)
    alasan = discord.ui.TextInput(label="Alasan Warn", placeholder="Spam", required=True)
    async def on_submit(self, i):
        try: n = add_warn(self.uid.value, self.alasan.value, str(i.user.id)); await i.response.send_message(f"<@{self.uid.value}> di warn! Total warn: {n}", ephemeral=True)
        except Exception as e: log_error("WARN_MODAL", e)
class GiveCoinsModal(discord.ui.Modal, title="Kasih Coins"):
    uid = discord.ui.TextInput(label="ID User", placeholder="123456789012345678", required=True)
    jumlah = discord.ui.TextInput(label="Jumlah Coins", placeholder="100", required=True)
    async def on_submit(self, i):
        try: total = add_coins(int(self.uid.value), int(self.jumlah.value)); await i.response.send_message(f"Coins <@{self.uid.value}> sekarang {total}!", ephemeral=True)
        except Exception as e: log_error("GIVECOINS", e)
@bot.command(name="setticket")
async def setticket_prefix(ctx, nomor: int = None):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    if nomor is None or nomor < 0: return await ctx.send("Cara: `!setticket 10` berikutnya ticket-011")
    save_cnt(TICKET_FILE, nomor); await ctx.send(f"{E('ticket')} Counter tiket diatur ke {nomor}, berikutnya **ticket-{nomor + 1:03d}**")
@bot.command(name="setvouch")
async def setvouch_prefix(ctx, nomor: int = None):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    if nomor is None or nomor < 0: return await ctx.send("Cara: `!setvouch 10`")
    save_cnt(VOUCH_FILE, nomor); await ctx.send(f"{E('vouch')} Counter vouch diatur ke {nomor}, berikutnya Vouch #{nomor + 1}")
@bot.command(name="setrep")
async def setrep_prefix(ctx, nomor: int = None):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    if nomor is None or nomor < 0: return await ctx.send("Cara: `!setrep 10`")
    save_cnt(REP_FILE, nomor); await ctx.send(f"{E('reputation')} Counter reputation diatur ke {nomor}, berikutnya MIPI-{nomor + 1}")
@bot.command(name="ceknomor")
async def ceknomor_prefix(ctx):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    await ctx.send(f"{E('ticket')} Tiket: {cnt(TICKET_FILE)} (berikutnya ticket-{cnt(TICKET_FILE) + 1:03d})\n{E('vouch')} Vouch: {cnt(VOUCH_FILE)}\n{E('reputation')} Reputation: MIPI-{cnt(REP_FILE)}")
@bot.command(name="tambahbarang")
async def tambahbarang_prefix(ctx, *, text=None):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    try: kategori, nama, harga = [x.strip() for x in text.split("|")]
    except Exception: return await ctx.send("Cara: `!tambahbarang vilog | 100 Robux | Rp 18.500`")
    k = kategori.lower(); d, lines = pl_lines(k)
    if d is None: return await ctx.send(f"Kategori `{k}` gak ketemu. Cek `!listbarang`")
    if any(pl_nama(l) == nama.lower() for l in lines): return await ctx.send(f"**{nama}** udah ada di {k}, pakai `!ubahharga`.")
    lines.append(f"{nama} - {harga}"); d[k]["items"] = "\n".join(lines); save_pl(d)
    await ctx.send(f"{E('done')} **{nama} - {harga}** ditambah ke **{d[k]['title']}**, langsung muncul di panel.")
@bot.command(name="hapusbarang")
async def hapusbarang_prefix(ctx, *, text=None):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    try: kategori, nama = [x.strip() for x in text.split("|")]
    except Exception: return await ctx.send("Cara: `!hapusbarang vilog | 100 Robux`")
    k = kategori.lower(); d, lines = pl_lines(k)
    if d is None: return await ctx.send(f"Kategori `{k}` gak ketemu. Cek `!listbarang`")
    baru = [l for l in lines if pl_nama(l) != nama.lower()]
    if len(baru) == len(lines): return await ctx.send(f"**{nama}** gak ketemu di {k}. Cek `!listbarang`")
    d[k]["items"] = "\n".join(baru); save_pl(d)
    await ctx.send(f"{E('done')} **{nama}** dihapus dari **{d[k]['title']}**, gak muncul lagi di panel.")
@bot.command(name="ubahharga")
async def ubahharga_prefix(ctx, *, text=None):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    try: kategori, nama, harga = [x.strip() for x in text.split("|")]
    except Exception: return await ctx.send("Cara: `!ubahharga vilog | 100 Robux | Rp 17.000`")
    k = kategori.lower(); d, lines = pl_lines(k)
    if d is None: return await ctx.send(f"Kategori `{k}` gak ketemu. Cek `!listbarang`")
    if not any(pl_nama(l) == nama.lower() for l in lines): return await ctx.send(f"**{nama}** gak ketemu di {k}, pakai `!tambahbarang`.")
    d[k]["items"] = "\n".join([f"{nama} - {harga}" if pl_nama(l) == nama.lower() else l for l in lines]); save_pl(d)
    await ctx.send(f"{E('done')} **{nama}** di {k} jadi {harga}.")
@bot.command(name="listbarang")
async def listbarang_prefix(ctx, kategori: str = None):
    if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
    d = load_pl()
    if kategori:
        k = kategori.lower()
        if k not in d: return await ctx.send("Kategori gak ketemu.")
        return await ctx.send(f"**{k}** - {d[k]['title']}\n{d[k]['items']}"[:1900])
    await ctx.send("Kategori: " + ", ".join(f"`{k}`" for k in d) + "\nLihat isi: `!listbarang vilog`")
@bot.command(name="panel")
async def panel_prefix(ctx):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
        await ctx.send(embed=make_mega_panel_embed(), view=MegaPanelView()); await safe_delete(ctx.message)
    except Exception as e: log_error("PANEL_PREFIX", e)
@bot.command(name="pay")
async def pay_prefix(ctx):
    try: await ctx.send(embed=make_pay_embed(), view=PayView()); await safe_delete(ctx.message)
    except Exception as e: log_error("PAY_PREFIX", e)
@bot.command(name="dana")
async def dana_prefix(ctx):
    try: await ctx.send(f"{E('dana')} DANA - {CFG('shop_name')}\nNomor: {PAY('dana')}\nNama: {PAY('dana_name')}"); await safe_delete(ctx.message)
    except Exception as e: log_error("DANA", e)
@bot.command(name="ovo")
async def ovo_prefix(ctx):
    try: await ctx.send(f"{E('ovo')} OVO - {CFG('shop_name')}\nNomor: {PAY('ovo')}\nNama: {PAY('ovo_name')}"); await safe_delete(ctx.message)
    except Exception as e: log_error("OVO", e)
@bot.command(name="gopay")
async def gopay_prefix(ctx):
    try: await ctx.send(f"{E('gopay')} GOPAY - {CFG('shop_name')}\nNomor: {PAY('gopay')}\nNama: {PAY('gopay_name')}"); await safe_delete(ctx.message)
    except Exception as e: log_error("GOPAY", e)
@bot.command(name="bank")
async def bank_prefix(ctx):
    try: await ctx.send(f"{E('bank')} TRANSFER BANK - {CFG('shop_name')}\n{PAY('bank')}\n{PAY('bank2')}"); await safe_delete(ctx.message)
    except Exception as e: log_error("BANK", e)
@bot.command(name="order")
async def order_prefix(ctx):
    try: await ctx.send(embed=make_order_embed(), view=WelcomeView()); await safe_delete(ctx.message)
    except Exception as e: log_error("ORDER", e)
@bot.command(name="help")
async def help_prefix(ctx):
    try: await ctx.send(embed=make_help_embed())
    except Exception as e: log_error("HELP", e)
@bot.command(name="pricelist")
async def pricelist_prefix(ctx):
    try:
        lay = make_pricelist_layout()
        if lay: await ctx.send(view=lay)
        else: await ctx.send(embed=make_pricelist_fallback(), view=PricelistFallbackView())
    except Exception as e: log_error("PL_PREFIX", e); await ctx.send(embed=make_pricelist_fallback(), view=PricelistFallbackView())
    await safe_delete(ctx.message)
@bot.command(name="ticket")
async def ticket_prefix(ctx):
    try:
        try: await ctx.send(view=make_ticket_panel_layout())
        except Exception as e: log_error("TICKET_LAYOUT_FAIL", e); await ctx.send(embed=make_ticket_panel(), view=TicketView())
        await safe_delete(ctx.message)
    except Exception as e: log_error("TICKET_PREFIX", e)
@bot.command(name="topsultan")
async def topsultan_prefix(ctx):
    try: await update_topsultan_message(); await ctx.send(f"{E('done')} Top Sultan udah di-update!", delete_after=5); await safe_delete(ctx.message)
    except Exception as e: log_error("TOPSULTAN", e)
@bot.command(name="addsultan")
async def addsultan_prefix(ctx, user: discord.Member = None, total: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user or total <= 0: return await ctx.send("Cara: !addsultan @user 1000000")
        add_sultan(user.id, total); add_order(user.id, "Manual - Sultan", total)
        await ctx.send(f"{E('done')} {user.mention} ditambah Rp {total:,} ke Top Sultan!".replace(",", "."))
        await update_topsultan_message()
    except Exception as e: log_error("ADDSULTAN", e)
@bot.command(name="saldo")
async def saldo_prefix(ctx, user: discord.Member = None):
    try: u = user or ctx.author; await ctx.send(embed=make_saldo_embed(u))
    except Exception as e: log_error("SALDO", e)
@bot.command(name="ceksaldo")
async def ceksaldo_prefix(ctx, user: discord.Member = None):
    try: u = user or ctx.author; await ctx.send(embed=make_saldo_embed(u))
    except Exception as e: log_error("CEKSALDO", e)
@bot.command(name="addsaldo")
async def addsaldo_prefix(ctx, user: discord.Member = None, jumlah: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user or jumlah <= 0: return await ctx.send("Cara: !addsaldo @user 100000")
        total = add_saldo(user.id, jumlah)
        await ctx.send(f"{E('done')} Saldo {user.mention} ditambah Rp {jumlah:,}! Saldo sekarang Rp {total:,}! Top Sultan ke-update!".replace(",", "."))
        await update_topsultan_message()
    except Exception as e: log_error("ADDSALDO_CMD", e)
@bot.command(name="kurangisaldo")
async def kurangisaldo_prefix(ctx, user: discord.Member = None, jumlah: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user or jumlah <= 0: return await ctx.send("Cara: !kurangisaldo @user 50000")
        total = remove_saldo(user.id, jumlah)
        await ctx.send(f"{E('done')} Saldo {user.mention} dikurangi Rp {jumlah:,}! Sisa saldo Rp {total:,}!".replace(",", "."))
        await update_topsultan_message()
    except Exception as e: log_error("KURANGISALDO_CMD", e)
@bot.command(name="minsaldo")
async def minsaldo_prefix(ctx, user: discord.Member = None, jumlah: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user or jumlah <= 0: return await ctx.send("Cara: !minsaldo @user 50000")
        total = remove_saldo(user.id, jumlah)
        await ctx.send(f"{E('done')} Saldo {user.mention} dikurangi Rp {jumlah:,}! Sisa saldo Rp {total:,}!".replace(",", "."))
        await update_topsultan_message()
    except Exception as e: log_error("MINSALDO_CMD", e)
@bot.command(name="setsaldo")
async def setsaldo_prefix(ctx, user: discord.Member = None, jumlah: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user: return await ctx.send("Cara: !setsaldo @user 100000")
        total = set_saldo(user.id, jumlah)
        await ctx.send(f"{E('done')} Saldo {user.mention} di-set jadi Rp {total:,}!".replace(",", "."))
        await update_topsultan_message()
    except Exception as e: log_error("SETSALDO_CMD", e)
@bot.command(name="panelsaldo")
async def panelsaldo_prefix(ctx):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        await ctx.send(embed=discord.Embed(title=f"{E('saldo')} PANEL SALDO - MIPI STORE", description="Kelola saldo member di sini!\n\nTambah Saldo = pilih user, isi nominal, beres!\nKurangi Saldo = pilih user, isi nominal\nCek Saldo = liat saldo member", color=GOLD), view=SaldoView())
    except Exception as e: log_error("PANELSALDO", e)
@bot.command(name="panelvouch")
async def panelvouch_prefix(ctx):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        await ctx.send(embed=discord.Embed(title=f"{E('vouch')} KASIH VOUCH - MIPI STORE", description="Udah order di MIPI STORE?\nKasih bintang + ulasan lu di sini!\n\nCaranya gampang:\n1. Klik tombol **Kasih Vouch** di bawah\n2. Isi produk, bintang 1-5, sama ulasan lu\n3. Langsung ke-post otomatis!", color=GOLD), view=VouchPanelView())
    except Exception as e: log_error("PANELVOUCH", e)
@bot.command(name="kirimstatus")
async def kirimstatus_prefix(ctx):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        await send_status_to_both(); await ctx.send(f"{E('done')} Panel Status udah dikirim!")
    except Exception as e: log_error("KIRIMSTATUS", e)
@bot.command(name="status")
async def status_prefix(ctx):
    try:
        await send_status_to_both(); await ctx.send(f"{E('done')} Udah di-update ke <#{STATUS_SHOP_CHANNEL_ID}> + <#{OPERATIONAL_CHANNEL_ID}>!", delete_after=5); await safe_delete(ctx.message)
    except Exception as e: log_error("STATUS", e)
@bot.command(name="operational")
async def operational_prefix(ctx):
    try: await ctx.send(embed=make_operational_embed())
    except Exception as e: log_error("OPERATIONAL", e)
@bot.command(name="open")
async def open_new_prefix(ctx, *, alasan: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        c = load_cfg(); c["shop_status"] = "open"; c["status_reason"] = ""; save_cfg(c)
        await send_status_to_both(); await ctx.send(f"@everyone {E('open')} **{CFG('shop_name')} BUKA!** Gas order sekarang! Ketik `!ticket`!")
    except Exception as e: log_error("OPEN_NEW", e)
@bot.command(name="close")
async def close_new_prefix(ctx, *, alasan: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        c = load_cfg(); c["shop_status"] = "closed"; c["status_reason"] = alasan; save_cfg(c)
        await send_status_to_both(); await ctx.send(f"{E('close')} **{CFG('shop_name')} TUTUP!** {alasan if alasan else 'Buka lagi besok ya!'}")
    except Exception as e: log_error("CLOSE_NEW", e)
@bot.command(name="setjam")
async def setjam_prefix(ctx, buka: str = "08:00", tutup: str = "23:00"):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        c = load_cfg(); c["open_time"] = buka; c["close_time"] = tutup; save_cfg(c)
        await ctx.send(f"{E('done')} Jam operasional jadi **{buka} - {tutup} WIB**!"); await send_status_to_both()
    except Exception as e: log_error("SETJAM", e)
@bot.command(name="ping")
async def ping_prefix(ctx):
    try: await ctx.send(f"Pong! Bot nyala | Server: {ctx.guild.name} | Member: {ctx.guild.member_count} | Ping: {round(bot.latency*1000)}ms")
    except Exception as e: log_error("PING", e)
@bot.command(name="info")
async def info_prefix(ctx):
    try: await ctx.send(embed=make_info_embed(ctx.guild))
    except Exception as e: log_error("INFO", e)
@bot.command(name="profile")
async def profile_prefix(ctx, user: discord.Member = None):
    try: u = user or ctx.author; await ctx.send(embed=make_profile_embed(u))
    except Exception as e: log_error("PROFILE", e)
@bot.command(name="daily")
async def daily_prefix(ctx):
    try:
        uid = ctx.author.id; d = get_level_data(uid)
        if d.get("daily") == today(): return await ctx.send("Daily udah di claim hari ini! Besok lagi ya!")
        d["daily"] = today(); save_level_data(uid, d); add_coins(uid, CFG("daily_reward")); add_xp(uid, 20)
        await ctx.send(f"{E('coins')} Daily claimed! {ctx.author.mention} +{CFG('daily_reward')} Coins +20 XP!")
    except Exception as e: log_error("DAILY", e)
@bot.command(name="coin")
async def coin_prefix(ctx, user: discord.Member = None):
    try: u = user or ctx.author; await ctx.send(f"{E('coins')} Coins {u.display_name}: {get_coins(u.id)}")
    except Exception as e: log_error("COIN", e)
@bot.command(name="stock")
async def stock_prefix(ctx):
    try: await ctx.send(embed=make_stock_embed())
    except Exception as e: log_error("STOCK", e)
@bot.command(name="promo")
async def promo_prefix(ctx, code: str = None):
    try:
        if code:
            p = check_promo(code)
            if p: await ctx.send(f"{E('promo')} Promo {p['code']} AKTIF! Diskon {p['disc']} persen - {p['desc']}")
            else: await ctx.send("Promo gak ketemu / udah expired!")
        else: await ctx.send(embed=make_promo_embed())
    except Exception as e: log_error("PROMO", e)
@bot.command(name="cekpromo")
async def cekpromo_prefix(ctx, code: str):
    try: p = check_promo(code); await ctx.send(f"{code.upper()} - Diskon {p['disc']} persen - {p['desc']}" if p else "Promo gak ada!")
    except Exception as e: log_error("CEKPROMO", e)
@bot.command(name="calculator")
async def calc_prefix(ctx, harga: int = 100000, disc: int = 0):
    try: final = calc_price(harga, disc); await ctx.send(f"Harga: {format_rp(harga)} | Diskon: {disc} persen | Akhir: {format_rp(final)}")
    except Exception as e: log_error("CALC", e)
@bot.command(name="afk")
async def afk_prefix(ctx, *, alasan: str = "AFK"):
    try: set_afk(ctx.author.id, alasan); await ctx.send(f"{E('afk')} {ctx.author.mention} AFK: {alasan}")
    except Exception as e: log_error("AFK_CMD", e)
@bot.command(name="orders")
async def orders_prefix(ctx):
    try:
        o = get_orders(ctx.author.id); txt = "\n".join([f"{x['produk']} - Rp {x['nominal']} - {x['time']}" for x in o[-5:]])
        await ctx.send(embed=discord.Embed(title=f"{E('order')} PESANAN KAMU", description=txt or "Belum ada pesanan!", color=BLUE))
    except Exception as e: log_error("ORDERS", e)
@bot.command(name="warns")
async def warns_prefix(ctx, user: discord.Member = None):
    try: u = user or ctx.author; w = get_warns(u.id); await ctx.send(f"{E('warn')} Warns {u.display_name}: {len(w)}")
    except Exception as e: log_error("WARNS", e)
@bot.command(name="blacklist")
async def bl_prefix(ctx, user: discord.Member = None):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user: return await ctx.send("Cara: !blacklist @user")
        add_blacklist(user.id); await ctx.send(f"{E('blacklist')} {user.mention} di blacklist!")
    except Exception as e: log_error("BL", e)
@bot.command(name="unblacklist")
async def unbl_prefix(ctx, user: discord.Member = None):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user: return await ctx.send("Cara: !unblacklist @user")
        remove_blacklist(user.id); await ctx.send(f"{E('done')} {user.mention} di unblacklist!")
    except Exception as e: log_error("UNBL", e)
@bot.command(name="warn")
async def warn_prefix(ctx, user: discord.Member = None, *, alasan: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if not user: return await ctx.send("Cara: !warn @user Spam")
        n = add_warn(user.id, alasan, str(ctx.author.id)); await ctx.send(f"{E('warn')} {user.mention} di warn! Total: {n}")
    except Exception as e: log_error("WARN_CMD", e)
@bot.command(name="addstock")
async def addstock_prefix(ctx, kategori: str = "", jumlah: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        total = add_stock(kategori.lower(), jumlah); await ctx.send(f"{E('stock')} Stock {kategori} sekarang {total}!")
    except Exception as e: log_error("ADDSTOCK_CMD", e)
@bot.command(name="addpromo")
async def addpromo_prefix(ctx, code: str = "", disc: int = 10):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        d = load_promo(); d.append({"code": code.upper(), "disc": disc, "desc": f"Diskon {disc} persen", "active": True}); save_promo(d); await ctx.send(f"{E('promo')} Promo {code.upper()} dibuat!")
    except Exception as e: log_error("ADDPROMO_CMD", e)
@bot.command(name="broadcast")
async def bc_prefix(ctx, *, pesan: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        await ctx.send(embed=discord.Embed(title=f"{E('broadcast')} PENGUMUMAN - {CFG('shop_name')}", description=pesan, color=GOLD))
    except Exception as e: log_error("BC", e)
@bot.command(name="say")
async def say_prefix(ctx, *, pesan: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        await ctx.send(pesan); await safe_delete(ctx.message)
    except Exception as e: log_error("SAY", e)
@bot.command(name="clear")
async def clear_prefix(ctx, jumlah: int = 10):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        await ctx.channel.purge(limit=jumlah + 1); await ctx.send(f"{jumlah} pesan dihapus!", delete_after=5)
    except Exception as e: log_error("CLEAR", e)
@bot.command(name="kick")
async def kick_prefix(ctx, user: discord.Member = None, *, alasan: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if user: await user.kick(reason=alasan); await ctx.send(f"{user.mention} di kick!")
    except Exception as e: log_error("KICK", e)
@bot.command(name="ban")
async def ban_prefix(ctx, user: discord.Member = None, *, alasan: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if user: await user.ban(reason=alasan); await ctx.send(f"{user.mention} di ban!")
    except Exception as e: log_error("BAN", e)
@bot.command(name="unban")
async def unban_prefix(ctx, *, name: str = ""):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        async for b in ctx.guild.bans():
            if name.lower() in b.user.name.lower(): await ctx.guild.unban(b.user); return await ctx.send(f"{b.user} di unban!")
        await ctx.send("User gak ketemu di ban list!")
    except Exception as e: log_error("UNBAN", e)
@bot.command(name="timeout")
async def timeout_prefix(ctx, user: discord.Member = None, menit: int = 10):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if user: await user.timeout(timedelta(minutes=menit)); await ctx.send(f"{user.mention} di timeout {menit} menit!")
    except Exception as e: log_error("TIMEOUT", e)
@bot.command(name="untimeout")
async def untimeout_prefix(ctx, user: discord.Member = None):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if user: await user.timeout(None); await ctx.send(f"{user.mention} di unmute!")
    except Exception as e: log_error("UNTIMEOUT", e)
@bot.command(name="givecoins")
async def givecoins_prefix(ctx, user: discord.Member = None, jumlah: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        if user: total = add_coins(user.id, jumlah); await ctx.send(f"{E('coins')} Coins {user.mention} sekarang {total}!")
    except Exception as e: log_error("GIVECOINS_CMD", e)
@bot.command(name="reset-pricelist")
async def reset_pl_cmd(ctx):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!", delete_after=5)
        json.dump(PRICELIST_DEFAULT, open(PL_FILE, "w"), indent=2); await ctx.send("Pricelist di reset!")
    except Exception as e: log_error("RESET", e)
@bot.command(name="avatar")
async def avatar_prefix(ctx, user: discord.Member = None):
    try: u = user or ctx.author; await ctx.send(embed=discord.Embed(title=f"Avatar {u.display_name}", color=PINK).set_image(url=u.display_avatar.url))
    except Exception as e: log_error("AVATAR", e)
@bot.command(name="banner")
async def banner_prefix(ctx):
    try: await ctx.send(embed=discord.Embed(title=f"{E('banner')} Banner MIPI STORE", color=PINK).set_image(url=CFG("banner")))
    except Exception as e: log_error("BANNER_CMD", e)
@bot.command(name="invite")
async def invite_prefix(ctx):
    try: await ctx.send(f"{E('join')} Invite MIPI STORE: https://discord.gg/mipistore\nInvite teman kamu, dapet 200 Coins!")
    except Exception as e: log_error("INVITE", e)
@bot.command(name="rules")
async def rules_prefix(ctx):
    try: await ctx.send(embed=discord.Embed(title=f"{E('rules')} PERATURAN - MIPI STORE", description="1. Dilarang menipu / scam\n2. Dilarang spam\n3. Hormati admin dan member lain\n4. Jangan TF sebelum admin konfirmasi\n5. Bukti TF wajib dikirim di tiket\n\nLanggar = Warn / Ban!", color=RED))
    except Exception as e: log_error("RULES", e)
@bot.command(name="maintenance")
async def maint_prefix(ctx):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        c = load_cfg(); c["maintenance"] = not c.get("maintenance", False); save_cfg(c); await ctx.send(f"{E('maintenance')} Maintenance: {'ON' if c['maintenance'] else 'OFF'}")
    except Exception as e: log_error("MAINT", e)
@bot.command(name="welcome")
async def welcome_prefix(ctx):
    try: await ctx.send(embed=make_welcome_embed(ctx.author), view=WelcomeView())
    except Exception as e: log_error("WELCOME_CMD", e)
@bot.command(name="giveaway")
async def giveaway_prefix(ctx, *, hadiah: str = "100 Robux"):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        d = jload(GIVE_FILE, {}); gid = (max([int(k) for k in d.keys()] + [0]) + 1)
        d[str(gid)] = {"prize": hadiah, "host": str(ctx.author.id), "joined": [], "time": now_str(), "menit": 60}; jsave(GIVE_FILE, d)
        await ctx.send(embed=discord.Embed(title=f"{E('giveaway')} GIVEAWAY - {hadiah}", description=f"Host: {ctx.author.mention}\nDurasi: 60 menit\n\nKlik tombol di bawah buat ikut!", color=GOLD), view=GiveawayView(gid))
    except Exception as e: log_error("GIVEAWAY_CMD", e)
@bot.command(name="endgiveaway")
async def endgiveaway_prefix(ctx, gid: int = 0):
    try:
        if not is_admin_ctx(ctx): return await ctx.send("Admin only!")
        d = jload(GIVE_FILE, {}); g = d.get(str(gid))
        if not g: return await ctx.send("Giveaway gak ketemu! Cek ID nya!")
        if not g["joined"]: return await ctx.send("Belum ada yang join!")
        win = random.choice(g["joined"]); await ctx.send(f"{E('giveaway')} Giveaway {g['prize']} selesai! Pemenang: <@{win}>! Hubungi admin buat klaim!"); del d[str(gid)]; jsave(GIVE_FILE, d)
    except Exception as e: log_error("ENDGIVE", e)
@bot.command(name="play")
async def play_prefix(ctx, *, query=None):
    global music_vc
    try:
        if not query: return await ctx.send(f"Mau muter apa? Contoh: `!play https://open.spotify.com/track/xxx` / `!play dj snake`")
        if not music_vc or not music_vc.is_connected():
            if not ctx.author.voice: return await ctx.send("Join voice dulu bro!")
            music_vc = await ctx.author.voice.channel.connect(self_deaf=False, self_mute=False)
        title_search = query
        if "spotify.com" in query and sp:
            try:
                if "/track/" in query:
                    tid = query.split("/track/")[1].split("?")[0].split("/")[0]
                    t = sp.track(tid); title_search = f"{t['name']} {t['artists'][0]['name']}"
                    await ctx.send(f"{E('done')} Spotify ketemu: **{t['name']}** - {t['artists'][0]['name']}")
                elif "/playlist/" in query:
                    pid = query.split("/playlist/")[1].split("?")[0].split("/")[0]
                    res = sp.playlist_tracks(pid, limit=30); c = 0
                    for item in res['items']:
                        tt = item['track']
                        if tt: music_queue.append((f"{tt['name']} {tt['artists'][0]['name']}", f"{tt['name']} - {tt['artists'][0]['name']}")); c += 1
                    await ctx.send(f"{E('done')} Playlist ditambahin! {c} lagu!")
                    if not music_vc.is_playing(): await music_play_next(ctx)
                    return
            except Exception as e:
                print(e); return await ctx.send(f"{E('error')} Link Spotify gak ketemu / Spotify API belum disetting!")
        elif "youtube.com" in query or "youtu.be" in query:
            return await ctx.send(f"{E('error')} YouTube dimatiin! Pake Spotify aja!")
        music_queue.append((title_search, title_search))
        await ctx.send(f"{E('play')} Ditambahin: **{title_search}**")
        if not music_vc.is_playing(): await music_play_next(ctx)
    except Exception as e: log_error("PLAY", e)
@bot.command(name="skip")
async def skip_prefix(ctx):
    try:
        if music_vc and music_vc.is_playing(): music_vc.stop(); await ctx.send(f"{E('skip')} Di-skip!")
        else: await ctx.send("Gak ada lagu!")
    except Exception as e: log_error("SKIP", e)
@bot.command(name="stop")
async def stop_prefix(ctx):
    try:
        music_queue.clear()
        if music_vc and music_vc.is_playing(): music_vc.stop()
        await ctx.send(f"{E('stop')} Musik berhenti, bot tetep nongkrong!")
    except Exception as e: log_error("STOP", e)
@bot.command(name="queue")
async def queue_prefix(ctx):
    try:
        if not music_queue and not music_current: return await ctx.send("Antrian kosong!")
        txt = f"{E('queue')} **Now Playing:** {music_current}\n\n"
        for i, (u, t) in enumerate(music_queue[:10], 1): txt += f"{i}. {t}\n"
        await ctx.send(txt)
    except Exception as e: log_error("QUEUE", e)
@bot.command(name="join")
async def join_prefix(ctx):
    global music_vc
    try:
        if ctx.author.voice:
            if music_vc and music_vc.is_connected(): await music_vc.move_to(ctx.author.voice.channel)
            else: music_vc = await ctx.author.voice.channel.connect(self_deaf=False, self_mute=False)
            await ctx.send(f"{E('join')} Join ke {ctx.author.voice.channel.name}!")
        else: await ctx.send("Join voice dulu!")
    except Exception as e: log_error("JOIN", e)
@bot.tree.command(name="ticket", description="Buka panel tiket MIPI STORE")
async def ticket_slash(interaction: discord.Interaction):
    try:
        try: await interaction.response.send_message(view=make_ticket_panel_layout())
        except: await interaction.response.send_message(embed=make_ticket_panel(), view=TicketView())
    except Exception as e: log_error("TICKET_SLASH", e)
@bot.tree.command(name="pricelist", description="Lihat pricelist MIPI STORE")
async def pricelist_slash(interaction: discord.Interaction):
    try:
        lay = make_pricelist_layout()
        if lay: await interaction.response.send_message(view=lay)
        else: await interaction.response.send_message(embed=make_pricelist_fallback(), view=PricelistFallbackView())
    except: await interaction.response.send_message(embed=make_pricelist_fallback(), view=PricelistFallbackView())
@bot.tree.command(name="panel", description="Buka Panel Admin")
async def panel_slash(interaction: discord.Interaction):
    if not is_admin_ctx(interaction): return await interaction.response.send_message("Admin only!", ephemeral=True)
    await interaction.response.send_message(embed=make_mega_panel_embed(), view=MegaPanelView())
@bot.tree.command(name="topsultan", description="Lihat Top Sultan MIPI STORE")
async def topsultan_slash(interaction: discord.Interaction):
    await update_topsultan_message()
    await interaction.response.send_message(f"{E('done')} Top Sultan udah di-update!", ephemeral=True)
@bot.tree.command(name="status", description="Lihat Status Shop + Operational Time")
async def status_slash(interaction: discord.Interaction):
    await interaction.response.send_message("Mengirim ke 2 channel...", ephemeral=True); await send_status_to_both()
@tasks.loop(minutes=10)
async def auto_topsultan_loop():
    await update_topsultan_message()
    await send_status_to_both()
@auto_topsultan_loop.before_loop
async def before_topsultan_loop():
    await bot.wait_until_ready()
@bot.event
async def on_ready():
    global music_vc
    try:
        bot.add_view(TicketView()); bot.add_view(TicketControlView()); bot.add_view(MegaPanelView()); bot.add_view(WelcomeView()); bot.add_view(PricelistFallbackView()); bot.add_view(PayView()); bot.add_view(ShopOpenCloseView()); bot.add_view(SaldoView()); bot.add_view(VouchPanelView())
        await bot.tree.sync(); print(f"Bot online sebagai {bot.user}")
        if not auto_topsultan_loop.is_running(): auto_topsultan_loop.start()
        await asyncio.sleep(2)
        if VOICE_CHANNEL_ID != 0:
            try:
                ch = bot.get_channel(VOICE_CHANNEL_ID)
                if ch is None: ch = await bot.fetch_channel(VOICE_CHANNEL_ID)
                if ch: music_vc = await ch.connect(self_deaf=False, self_mute=False); print(f"AFK nongkrong di #{ch.name}")
            except Exception as e: print(f"AFK gagal: {e}")
    except Exception as e: log_error("ON_READY", e)
if __name__ == "__main__":
    try:
        if not TOKEN: print("DISCORD_TOKEN GAK KETEMU!")
        else: print("MIPI STORE Bot Starting..."); bot.run(TOKEN)
    except Exception as e: log_error("BOT_RUN", e)
# ===== BAGIAN 2 SELESAI =====
