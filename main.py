import telebot  # تم تصحيح الحرف هنا من I إلى i
from telebot import types
import time

# --- إعدادات الماكس ---
TOKEN = "8686621766:AAFGT7P2-AlM_F0-1VzFYtnd8hFxpAL-Kq4"
ADMIN_ID = 1706616766  # يوسف العسل
CHANNEL_USER = "@YUSU_F24" 
GROUP_USER = "@Y_USUF24" 
bot = telebot.TeleBot(TOKEN)

# --- قاعدة بيانات V8 الماسية ---
db = {
    "settings": {"sleep": False, "secretary": True, "call_mode": True},
    "serial": 0,
    "archive": [],
    "voices": {},
    "calls": {} # لتخزين طلبات الاتصال
}

# --- 1. نظام الاشتراك المزدوج الماكس ---
def check_sub(m):
    if m.from_user.id == ADMIN_ID or m.chat.type != 'private': return True
    try:
        ch = bot.get_chat_member(CHANNEL_USER, m.from_user.id).status
        gp = bot.get_chat_member(GROUP_USER, m.from_user.id).status
        if ch in ['member', 'administrator', 'creator'] and gp in ['member', 'administrator', 'creator']:
            return True
    except: pass
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(types.InlineKeyboardButton("📢 قناة يوسف", url=f"https://t.me/{CHANNEL_USER[1:]}"),
               types.InlineKeyboardButton("💬 مجموعة يوسف", url=f"https://t.me/{GROUP_USER[1:]}"),
               types.InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="verify"))
    bot.send_message(m.chat.id, "🅈 🅄 🅂 🅄 🄵\nلازم تشترك بالقناة والمجموعة يا عسل لتستخدم محرك V8 🏎️", reply_markup=markup)
    return False

# --- 2. ميزة الاتصال (النظام الأساسي V8 Call) ---
def call_system(m):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📞 طلب اتصال مباشر مع يوسف", callback_data=f"req_call_{m.from_user.id}"))
    bot.send_message(m.chat.id, "تريد تحكي مع يوسف؟ اضغط الزر ونرسل له طلبك يا عسل 👇", reply_markup=markup)

# --- 3. بناء القائمة الهرمية (عسل) ---
def get_honey_list():
    if not db["archive"]: return "⚠️ الأرشيف خالي يا ملك."
    text = "🍯 **أرشيف مرسيدس V8 ULTRA MAX** 🍯\n⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
    cats = {"فيديو": "🎬", "تطبيق": "📱", "ملف": "📦", "صورة": "🖼️", "وصفة": "📝"}
    for label, emoji in cats.items():
        items = [i for i in db["archive"] if i['type'] == label]
        if items:
            text += f"\n{emoji} **{label}**:\n"
            for item in items:
                text += f" {item['id']}- {item['name']}\n"
    return text

# --- 4. المحرك الرئيسي ---
@bot.message_handler(func=lambda m: True, content_types=['text', 'photo', 'video', 'document', 'voice'])
def master_v8(m):
    uid = m.from_user.id
    if db["settings"]["sleep"] and uid != ADMIN_ID: return
    if not check_sub(m): return

    # تعلم الأصوات للأدمن
    if uid == ADMIN_ID and m.content_type == 'voice' and m.caption:
        db["voices"][m.caption.strip().lower()] = m.voice.file_id
        return bot.reply_to(m, "✅ تم حفظ البصمة في ذاكرة المرسيدس V8!")

    if m.text:
        txt = m.text.strip().lower()
        if txt == "عسل": return bot.reply_to(m, get_honey_list(), parse_mode="Markdown")
        if txt == "اتصال": return call_system(m)
        if txt == "لوحة" and uid == ADMIN_ID:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("💤 وضع النوم", callback_data="t_sleep"),
                       types.InlineKeyboardButton("📞 وضع الاتصال", callback_data="t_call"))
            return bot.send_message(m.chat.id, "⚙️ **لوحة التحكم V8 MAX**", reply_markup=markup)

        # الرد الصوتي والبحث الذكي
        if txt in db["voices"]: return bot.send_voice(m.chat.id, db["voices"][txt])
        for item in db["archive"]:
            if txt == str(item['id']) or txt in item['name'].lower():
                return bot.copy_message(m.chat.id, ADMIN_ID, item['msg_id'], caption=f"🚀 طلبك من قطار يوسف: {item['name']}")

    # نظام الرفع (يوسف فقط)
    if uid == ADMIN_ID and m.content_type in ['photo', 'video', 'document']:
        db["serial"] += 1
        cat = "ملف"
        if m.content_type == 'video': cat = "فيديو"
        elif m.content_type == 'photo': cat = "صورة"
        elif m.document and m.document.file_name.endswith('.apk'): cat = "تطبيق"
        
        name = m.caption if m.caption else f"{cat} {db['serial']}"
        db["archive"].append({"id": db["serial"], "name": name, "type": cat, "msg_id": m.message_id})
        
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🗑️ حذف", callback_data=f"del_{db['serial']}"),
                   types.InlineKeyboardButton("📝 تعديل", callback_data=f"edit_{db['serial']}"))
        bot.reply_to(m, f"💎 **تمت الأرشفة في V8**\nالرقم: {db['serial']}\nالاسم: {name}", reply_markup=markup)

# --- 5. معالجة الأزرار (بما فيها الاتصال) ---
@bot.callback_query_handler(func=lambda call: True)
def calls_v8(call):
    if call.data.startswith("req_call_"):
        user_id = call.data.split("_")[2]
        bot.send_message(ADMIN_ID, f"🔔 **طلب اتصال جديد!**\nالمستخدم: {user_id}\nهل تريد القبول؟", 
                         reply_markup=types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("✅ قبول", callback_data=f"acc_call_{user_id}")))
        bot.answer_callback_query(call.id, "تم إرسال طلبك ليوسف يا عسل 🌸")
    
    elif call.data.startswith("acc_call_"):
        uid = call.data.split("_")[2]
        bot.send_message(uid, "✅ وافق يوسف على اتصالك! ابدأ بإرسال بصماتك الآن.")
        bot.answer_callback_query(call.id, "بدأت المحادثة!")

bot.infinity_polling()
