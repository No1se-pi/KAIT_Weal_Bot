import asyncio
import logging
import os
import random
import sqlite3
from pathlib import Path
from typing import Dict, List

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/your_channel")
VK_URL = os.getenv("VK_URL", "https://vk.com/your_page")
TG_MEDIA_URL = os.getenv("TG_MEDIA_URL", "https://t.me/your_media_channel")
MAX_URL = os.getenv("MAX_URL", "https://max.ru/")
BOT_ADMINS = {
    int(x.strip())
    for x in os.getenv("BOT_ADMINS", "").split(",")
    if x.strip().isdigit()
}

if not BOT_TOKEN:
    raise RuntimeError("Не найден BOT_TOKEN в .env")

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "bot_data.sqlite3"
MEMES_DIR = BASE_DIR / "media" / "memes"

logging.basicConfig(level=logging.INFO)

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher()


# =========================
# КОНТЕНТ
# =========================
WELCOME_PHOTO = "media/main/welcome.jpg"
WELCOME_TEXT = (
    "<b>Привет 👋</b>\n\n"
    "Это уточка - помощник администратора.\n\n"
    "Уточка очень старалась и была бы благодарна если бы вы подписались на нас.\n\n"
    "Когда вы подпишитесь, используйте весь свой опыт и силу, чтобы нажать на кнопку <b>продолжить</b>."
)

MAIN_PHOTO = "media/main/main.jpg"
MAIN_TEXT = (
    "<b>Главное меню 🚀</b>\n\n"
    "Выберите интересующий раздел.\n\n" \
    "Если вам было просто интересно посмотреть что на QR коде, можете посмотреть мемы в соответствующем разделе ^-^"
)

TEAM_PHOTO = "media/team/team.jpg"
TEAM_TEXT = (
    "<b>Команда КАИТ 20 🧠</b>\n\n"
    "Мы — ИТ-команда из колледжа КАИТ 20.\n\n"
    "За время подготовки у нас сменилось несколько наставников, "
    "состав команды тоже пережил не один \"патч\" — но мы не развалились, "
    "а стали только стабильнее.\n\n"
    "Каждое изменение — как обновление системы: где-то фикс багов, "
    "где-то апгрейд навыков.\n\n"
    "В итоге собралась команда, которая умеет быстро адаптироваться, "
    "не теряется в хаосе и доводит задачи до результата.\n\n"
    "Мы не просто пишем код — мы умеем выживать в реальных условиях разработки 😄"
)

PARTICIPANTS: Dict[str, Dict[str, str]] = {
    "captain": {
        "title": "Ярослав Б.",
        "photo": "media/participants/captain.jpg",
        "text": (
            "<b>Ярослав Бойков</b>\n\n"
            "Второй курс КАИТ 20 (Если вы ещё не поняли что наша команда от туда ^-^)\n"
            "По направлению \"Информационная безопасность автоматизированных систем\"\n\n"
            "Мечтаю рабоать в Яндекс, давно изучаю программирование <i>(Если быть точнее алгоритмы, ML, парсинг и скриптинг)</i>\n"
            "Работал над более 30 проектами и участвовал в самых различных олимпиалах.\n\n"
            "Есть квалификации и навыки в робототехнике, продивинутой математике и изучаю Английский с Японским"
        ),
    },
    "u1": {
        "title": "Ахмад",
        "photo": "media/participants/u1.jpg",
        "text": (
            "<b>Ахмад</b>\n\n"
            "Крипто-энтузиаст и разработчик. Создаю ботов, анализирую рынок и внедряю автоматизированные решения для трейдинга."
        ),
    },
    "u2": {
        "title": "Руслан",
        "photo": "media/participants/u2.jpg",
        "text": (
            "<b>Руслан</b>\n\n"
            
            "Я Фалилеев Руслан.\n" 
            "Учусь в КАИТ 20\n" 
            "Моя Мечта это   ~~ стать програмистом ~~ поспать .\n\n"

            "Занял 3 место в чемпионате высоких технологий.\n"
            "Очень активный человек\n"
            "Почти в каждом мероприятии колледжа.\n\n"

            "Мои проекты  || GitHub - github.com/kievsky332 ||"

            "\n\n<i>P.S. От разработчкика.\nОн правда сам такое фото отправил.</i>"
        ),
    },
    "u3": {
        "title": "Ярослав Ф.",
        "photo": "media/participants/u3.jpg",
        "text": (
            "<b>Ярослав Ф.</b>\n\n"
            "Я, Федотов Ярослав,\n"
            "учусь в колледже КАИТ №20 по специальности «Системный администратор».\n\n"
            "Также я посещаю театральный кружок «АйтиАрт».\n"
            "Я активный, весёлый и успешный молодой человек.\n\n"
            "Характер скверный... не женат."
        ),
    },
    "u4": {
        "title": "Вадим",
        "photo": "media/participants/u4.jpg",
        "text": (
            "<b>Колындёнков Вадим Дмитриевич</b>\n\n"
            "Колледж автоматизации и информационных технологий №20,\n"
            "2 курс по специальности Информационные системы и программирование,\n\n"
            "Активно участвую в жизни колледжа,\n"
            "был председателем студенческого совета своего отделения, активно участвовал в волонтёрских направлениях,\n"
            "сейчас активно занимаюсь медиа сферой, состою в студенческом медиа центре своего колледжа, принимал участие в больших мероприятиях от движения первых, так же занимаюсь программированием."
        ),
    },
}


# =========================
# БАЗА ДАННЫХ
# =========================
def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                started_at TEXT DEFAULT CURRENT_TIMESTAMP,
                last_seen_at TEXT DEFAULT CURRENT_TIMESTAMP,
                continued_after_welcome INTEGER DEFAULT 0
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS counters (
                key TEXT PRIMARY KEY,
                value INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        for key in ["start_hits", "welcome_passes"]:
            cur.execute(
                "INSERT OR IGNORE INTO counters(key, value) VALUES(?, 0)",
                (key,),
            )
        conn.commit()


def upsert_user(user) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO users(user_id, username, first_name)
            VALUES(?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username = excluded.username,
                first_name = excluded.first_name,
                last_seen_at = CURRENT_TIMESTAMP
            """,
            (user.id, user.username, user.first_name),
        )
        conn.commit()


def incr_counter(key: str) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("UPDATE counters SET value = value + 1 WHERE key = ?", (key,))
        conn.commit()


def mark_welcome_passed(user_id: int) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT continued_after_welcome FROM users WHERE user_id = ?",
            (user_id,),
        )
        row = cur.fetchone()
        already_passed = bool(row[0]) if row else False

        cur.execute(
            """
            UPDATE users
            SET continued_after_welcome = 1,
                last_seen_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
            """,
            (user_id,),
        )

        if not already_passed:
            cur.execute(
                "UPDATE counters SET value = value + 1 WHERE key = 'welcome_passes'"
            )
        conn.commit()


def get_stats() -> Dict[str, int]:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()

        cur.execute("SELECT value FROM counters WHERE key = 'start_hits'")
        start_hits = cur.fetchone()[0]

        cur.execute("SELECT value FROM counters WHERE key = 'welcome_passes'")
        welcome_passes = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM users")
        unique_users = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM users WHERE continued_after_welcome = 1")
        unique_passed_users = cur.fetchone()[0]

    return {
        "start_hits": start_hits,
        "welcome_passes": welcome_passes,
        "unique_users": unique_users,
        "unique_passed_users": unique_passed_users,
    }


# =========================
# КЛАВИАТУРЫ
# =========================
def welcome_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="📢 Подписаться на канал", url=CHANNEL_URL)
    kb.button(text="✅ Продолжить", callback_data="welcome:continue")
    kb.adjust(1, 1)
    return kb.as_markup()


def main_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="👥 Участники", callback_data="menu:participants")
    kb.button(text="📡 Медиа", callback_data="menu:media")
    kb.button(text="🧠 Команда", callback_data="menu:team")
    kb.button(text="🖼 Ваш мем", callback_data="menu:meme")
    kb.adjust(1, 2, 1)
    return kb.as_markup()


def participants_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="Ярослав Б. 👾", callback_data="participant:captain")
    kb.button(text="Ахмад 😎", callback_data="participant:u1")
    kb.button(text="Руслан 🤪", callback_data="participant:u2")
    kb.button(text="Ярослав Ф. 🎤", callback_data="participant:u3")
    kb.button(text="Вадим 🦄", callback_data="participant:u4")
    kb.button(text="⬅️ Вернуться", callback_data="back:main")
    kb.adjust(1, 2, 2, 1)
    return kb.as_markup()


def media_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="VK", url=VK_URL)
    kb.button(text="TG канал", url=TG_MEDIA_URL)
    kb.button(text="Max", url=MAX_URL)
    kb.button(text="⬅️ Вернуться", callback_data="back:main")
    kb.adjust(3, 1)
    return kb.as_markup()


def back_main_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ Вернуться", callback_data="back:main")
    return kb.as_markup()


def meme_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🔄 Обновить мем", callback_data="menu:meme")
    kb.button(text="⬅️ Вернуться", callback_data="back:main")
    kb.adjust(1, 1)
    return kb.as_markup()


# =========================
# УТИЛИТЫ
# =========================
def photo_input(relative_path: str) -> FSInputFile:
    path = BASE_DIR / relative_path
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {path}")
    return FSInputFile(path)


def collect_memes() -> List[Path]:
    if not MEMES_DIR.exists():
        return []

    files: List[Path] = []
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
        files.extend(MEMES_DIR.glob(ext))
    return sorted(files)


async def send_new_screen(
    message: Message,
    photo_path: str,
    text: str,
    keyboard: InlineKeyboardMarkup,
) -> None:
    await message.answer_photo(
        photo=photo_input(photo_path),
        caption=text,
        reply_markup=keyboard,
    )


async def edit_screen(
    callback: CallbackQuery,
    photo_path: str,
    text: str,
    keyboard: InlineKeyboardMarkup,
) -> None:
    await callback.message.edit_media(
        media=InputMediaPhoto(
            media=photo_input(photo_path),
            caption=text,
            parse_mode=ParseMode.HTML,
        ),
        reply_markup=keyboard,
    )


async def safe_edit_screen(
    callback: CallbackQuery,
    photo_path: str,
    text: str,
    keyboard: InlineKeyboardMarkup,
) -> None:
    try:
        await edit_screen(callback, photo_path, text, keyboard)
    except Exception:
        await send_new_screen(callback.message, photo_path, text, keyboard)


async def send_main_menu_new(message: Message) -> None:
    await send_new_screen(message, MAIN_PHOTO, MAIN_TEXT, main_menu_kb())


async def edit_main_menu(callback: CallbackQuery) -> None:
    await safe_edit_screen(callback, MAIN_PHOTO, MAIN_TEXT, main_menu_kb())


async def send_welcome_new(message: Message) -> None:
    await send_new_screen(message, WELCOME_PHOTO, WELCOME_TEXT, welcome_kb())


async def edit_participants_menu(callback: CallbackQuery) -> None:
    await safe_edit_screen(
        callback,
        TEAM_PHOTO,
        "<b>Участники 👥</b>\n\nВыберите карточку участника.",
        participants_kb(),
    )


async def edit_participant_card(callback: CallbackQuery, key: str) -> None:
    data = PARTICIPANTS[key]
    await safe_edit_screen(
        callback,
        data["photo"],
        data["text"],
        back_main_kb(),
    )


async def edit_media_block(callback: CallbackQuery) -> None:
    await safe_edit_screen(
        callback,
        MAIN_PHOTO,
        "<b>Медиа 📡</b>\n\nНаши ссылки на каналы во всех соцсетях ❤️",
        media_kb(),
    )


async def edit_team_block(callback: CallbackQuery) -> None:
    await safe_edit_screen(
        callback,
        TEAM_PHOTO,
        TEAM_TEXT,
        back_main_kb(),
    )


async def edit_random_meme(callback: CallbackQuery) -> None:
    memes = collect_memes()
    if not memes:
        try:
            await callback.message.edit_caption(
                caption="В папке <code>media/memes</code> пока нет мемов.",
                reply_markup=meme_kb(),
                parse_mode=ParseMode.HTML,
            )
        except Exception:
            await callback.message.answer(
                "В папке <code>media/memes</code> пока нет мемов.",
                reply_markup=meme_kb(),
            )
        return

    meme_path = random.choice(memes)
    await safe_edit_screen(
        callback,
        str(meme_path.relative_to(BASE_DIR)),
        "<b>Ваш мем 🖼</b>",
        meme_kb(),
    )


# =========================
# ХЕНДЛЕРЫ
# =========================
@dp.message(Command("start"))
async def cmd_start(message: Message) -> None:
    upsert_user(message.from_user)
    incr_counter("start_hits")
    await send_welcome_new(message)


@dp.message(Command("stat"))
async def cmd_stat(message: Message) -> None:
    upsert_user(message.from_user)

    if BOT_ADMINS and message.from_user.id not in BOT_ADMINS:
        return

    stats = get_stats()
    text = (
        "<b>Статистика бота</b>\n\n"
        f"Всего нажатий /start: <b>{stats['start_hits']}</b>\n"
        f"Прошли экран приветствия: <b>{stats['welcome_passes']}</b>\n"
        f"Уникальных пользователей: <b>{stats['unique_users']}</b>\n"
        f"Уникально прошли дальше: <b>{stats['unique_passed_users']}</b>"
    )
    await message.answer(text)


@dp.callback_query(F.data == "welcome:continue")
async def welcome_continue(callback: CallbackQuery) -> None:
    upsert_user(callback.from_user)
    mark_welcome_passed(callback.from_user.id)
    await callback.answer()
    await edit_main_menu(callback)


@dp.callback_query(F.data == "back:main")
async def back_main(callback: CallbackQuery) -> None:
    await callback.answer()
    await edit_main_menu(callback)


@dp.callback_query(F.data == "menu:participants")
async def open_participants(callback: CallbackQuery) -> None:
    await callback.answer()
    await edit_participants_menu(callback)


@dp.callback_query(F.data.startswith("participant:"))
async def open_participant(callback: CallbackQuery) -> None:
    await callback.answer()
    key = callback.data.split(":", maxsplit=1)[1]
    if key not in PARTICIPANTS:
        await callback.message.answer("Участник не найден.")
        return
    await edit_participant_card(callback, key)


@dp.callback_query(F.data == "menu:media")
async def open_media(callback: CallbackQuery) -> None:
    await callback.answer()
    await edit_media_block(callback)


@dp.callback_query(F.data == "menu:team")
async def open_team(callback: CallbackQuery) -> None:
    await callback.answer()
    await edit_team_block(callback)


@dp.callback_query(F.data == "menu:meme")
async def open_meme(callback: CallbackQuery) -> None:
    await callback.answer()
    await edit_random_meme(callback)


@dp.message()
async def fallback(message: Message) -> None:
    upsert_user(message.from_user)
    await message.answer("Используйте /start")


# =========================
# ЗАПУСК
# =========================
async def main() -> None:
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())