#BY: @VHX_X
#channel: @py_2j
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import json
import os

TOKEN = '8952654662:AAE7iq_cj5YPHu6BInil3nJ94zl3bDilJWg'
ADMIN_ID = 6302095446

bot = telebot.TeleBot(TOKEN)
pending_buttons = {}
users_ids = set()

DATA_FILE = 'data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {
        'admins': [ADMIN_ID],
        'banned': [],
        'welcome_message': 'مرحبا بك في البوت',
        'buttons': {},
        'bot_mode': 'free'
    }

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

data = load_data()

def is_admin(user_id):
    return user_id in data['admins']

def is_banned(user_id):
    return user_id in data['banned']

def main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    buttons = []
    for name in data['buttons']:
        buttons.append(KeyboardButton(name))
    if buttons:
        markup.add(*buttons)
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    users_ids.add(user_id)
    if is_banned(user_id):
        bot.reply_to(message, 'تم حظرك من استخدام البوت')
        return
    bot.reply_to(message, data['welcome_message'], reply_markup=main_menu())

@bot.message_handler(func=lambda message: message.text in data['buttons'])
def handle_button(message):
    user_id = message.from_user.id
    if is_banned(user_id):
        return

    if data.get('bot_mode') == 'vip':
        bot.reply_to(message, 'هذا البوت علي وضع ال VIP الآن، للشحن تواصل مع المطور @Yousseflegned12')
        return

    button_name = message.text
    button_content = data['buttons'].get(button_name, 'لا يوجد محتوى')
    bot.reply_to(message, button_content)

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    user_id = message.from_user.id
    if not is_admin(user_id):
        bot.reply_to(message, '❌ انت لست مشرفاً')
        return

    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton('➕ زر جديد', callback_data='add_button'),
        InlineKeyboardButton('📢 اذاعة للكل', callback_data='broadcast'),
        InlineKeyboardButton('🔓 وضع مجاني', callback_data='free_mode'),
        InlineKeyboardButton('💎 وضع VIP', callback_data='vip_mode')
    )
    bot.send_message(user_id, 'لوحة التحكم', reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    user_id = call.from_user.id

    if not is_admin(user_id):
        bot.answer_callback_query(call.id, 'غير مصرح')
        return

    bot.answer_callback_query(call.id)

    if call.data == 'vip_mode':
        data['bot_mode'] = 'vip'
        save_data(data)
        bot.send_message(user_id, '✅ تم تفعيل وضع VIP')

    elif call.data == 'free_mode':
        data['bot_mode'] = 'free'
        save_data(data)

        for uid in users_ids:
            try:
                bot.send_message(uid, 'لقد تم جعل البوت علي الوضع المجاني 🔥')
            except:
                pass

        bot.send_message(user_id, '✅ تم تفعيل الوضع المجاني')

    elif call.data == 'add_button':
        bot.send_message(user_id, 'أرسل اسم الزر')
        pending_buttons[user_id] = {'step': 'waiting_for_name'}

    elif call.data == 'broadcast':
        bot.send_message(user_id, 'أرسل الرسالة')
        pending_buttons[user_id] = {'step': 'waiting_for_broadcast'}

@bot.message_handler(func=lambda message: message.from_user.id in pending_buttons)
def handle_pending(message):
    user_id = message.from_user.id
    step_info = pending_buttons.get(user_id)

    if not step_info:
        return

    if step_info['step'] == 'waiting_for_name':
        step_info['button_name'] = message.text
        step_info['step'] = 'waiting_for_content'
        bot.reply_to(message, 'أرسل المحتوى')

    elif step_info['step'] == 'waiting_for_content':
        data['buttons'][step_info['button_name']] = message.text
        save_data(data)
        pending_buttons.pop(user_id)
        bot.reply_to(message, '✅ تم')

    elif step_info['step'] == 'waiting_for_broadcast':
        for uid in users_ids:
            try:
                bot.send_message(uid, message.text)
            except:
                pass
        pending_buttons.pop(user_id)
        bot.reply_to(message, '✅ تم')

@bot.message_handler(func=lambda message: True)
def unknown(message):
    if is_banned(message.from_user.id):
        return
    bot.reply_to(message, '❌ امر غير معروف', reply_markup=main_menu())

if __name__ == '__main__':
    bot.infinity_polling()
