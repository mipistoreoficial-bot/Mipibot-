# ===== EMOJI MIPI STORE =====
# Ganti pakai emoji Nitro: <:nama:id>  atau gerak: <a:nama:id>
# Cara ambil: ketik \:namaemoji: di Discord, copy hasilnya

EMOJI = {
    "ticket": "<a:ticket2:1584644586410737785>",
    "pricelist": "<a:label:1585122784630022154>",
    "pay": "<:pay:1584321991215947926>",
    "saldo": "<a:duit2:1584939574642352198>",
    "stock": "<a:box:1585126510770131055>",
    "promo": "<:promo:1580555700495716352>",
    "sultan": "<a:dm:1584937348028829756>",
    "vouch": "<a:star:1585127527712817202>",
    "reputation": "<a:emoji_74:1585125805153853481>",
    "admin": "<a:adminmp:1585128532625850460>",
    "jualan": "<a:Keranjang:1584642751960457376>",
    "toko": "<a:emoji_2:1577198135183282369>",
    "music": "<a:music:1585134287257206784>",
    "vilog": "<a:robux1:1585524561498345594>",
    "send": "<a:robux1:1585524561498345594>",
    "payout": "<a:robux1:1585524561498345594>",
    "nitro": "<a:nitro1:1584936583990214656>",
    "serverboost": "<a:boost:1584641413235212449>",
    "limited": "<a:cris1:1584939500721672222>",
    "offsale": "<a:cris:1584936505296814080>",
    "robloxplus": "<:robloxplus:1585124907384307793>",
    "jasabot": "<:bot_dc:1580555027758579722>",
    "jasasetup": "<a:box:1585126510770131055>",
    "perbaikidc": "<:coding:1580556130009088040>",
    "done": "<a:emoji_74:1585125820815507546>",
    "habis": "<a:sold:1585140561437007992>",
    "ready": "<a:HXboxopen:980789202839027772>",
    "error": "<a:awas:1584937507987136573>",
    "loading": "<a:loading:1585142205675208746>",
    "buyer": "<a:rmb:1584937578811891794>",
    "produk": "<a:box:1585126510770131055>",
    "nominal": "<a:moni:1584937797750493345>",
    "tanggal": "<:date:1585147960692310177>",
    "open": "<a:emoji_2:1577198135183282369>",
    "welcome": "<a:hloo:1585180129443848202>",
    "claim": "<a:emoji_86:1585142265892839514>",
    "close": "<a:emoji_122:1585618711023460352>",
    "order": "<a:Keranjang:1584642751960457376>",
    "help": "<a:hloo:1585180129443848202>",
    "info": "<a:emoji_119:1585618626873004052>",
    "rules": "<a:buku:1584644196524892250>",
    "giveaway": "<a:emoji_2:1577202087807295529>",
    "level": "<:emoji_123:1585618751783698563>",
    "coins": "<a:coin:1585619756088565780>",
    "afk": "<:emoji_121:1585618682137153597>",
    "rating": "<a:star:1585127527712817202>",
    "medali": "<a:1_:1584644386874990714>",
    "play": "<:play:1585618813150564404>",
    "skip": "<:skip:1585618655771627582>",
    "stop": "<a:stop:1585620627526647808>",
    "queue": "<:em:1585621430760898750>",
    "join": "<:join:1585621950372388895>",
    "edit": "<:edit:1585622364845117440>",
    "tambah": "<a:plus:1585622772770672660>",
    "hapus": "<a:hapus:1585623544698511570>",
    "reset": "<:reset:1585623897947111555>",
    "banner": "<:banner:1585624308322140240>",
    "broadcast": "<a:announce:1584644545747099739>",
    "statistik": "<a:emoji_71:1585125390043582637>",
    "maintenance": "<a:loading:1585142205675208746>",
    "warn": "<a:awas:1585179813965078621>",
    "blacklist": "<a:awas:1584937507987136573>",
    "dana": "<:dana1:1585592423344504942>",
    "ovo": "<:ovo:1585590036454187098>",
    "gopay": "<:GoPay1:1584320250189578320>",
    "bank": "🏦",
    "qris": "<:qris:1584320567425761372>",
    "next": "<a:next:1585625755298304020>",
    "back": "<a:back:1585625727884070972>",
}

def E(k):
    return EMOJI.get(k) or "<a:partic:1584937646319476766>"

def PE(k):
    import discord
    v = EMOJI.get(k) or "<a:partic:1584937646319476766>"
    try:
        return discord.PartialEmoji.from_str(v.strip())
    except:
        return v
