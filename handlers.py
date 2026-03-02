import asyncio
import logging
import re
from aiogram import Router, F, html
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
    BufferedInputFile,
)
from aiogram.utils.chat_action import ChatActionSender
from database import Database
from youtube_client import YoutubeClient
from services import ChannelService
from utils import parse_compare_args, split_text
from plotting import generate_comparison_chart

router = Router()

# ── Persistent reply keyboard (main menu) ──────────────────────────────────
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎥 VODs"), KeyboardButton(text="🎬 Shorts")],
        [KeyboardButton(text="ℹ️ Help")],
    ],
    resize_keyboard=True,
    input_field_placeholder="Tap a button or type a command…",
)

# ── FSM states for button-driven compare flow ──────────────────────────────
class CompareStates(StatesGroup):
    waiting_for_channels = State()

def get_keyboard(current_mode: str) -> InlineKeyboardMarkup:
    target_mode = "Shorts" if current_mode == "VODs" else "VODs"
    callback_data = "mode:short" if current_mode == "VODs" else "mode:vod"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"Switch to {target_mode}", callback_data=callback_data)]
    ])

@router.message(Command("start", "help"))
async def cmd_welcome(message: Message, state: FSMContext):
    await state.clear()
    text = (
        "👋 <b>Welcome to YT-Vantage!</b>\n\n"
        "I can help you compare the most popular videos of your favorite YouTubers.\n\n"
        "<b>Use the buttons below</b> or type a command:\n\n"
        "🎥 <b>VODs</b> — Compare top VODs\n"
        "🎬 <b>Shorts</b> — Compare top Shorts\n\n"
        "<b>Or use commands:</b>\n"
        "• /compare channel1 vs channel2\n"
        "• /compare -s channel1 vs channel2\n\n"
        "<b>Separators:</b>  <code>vs</code>  or  <code>,</code>\n"
        "<i>Example:</i> <code>/compare PewDiePie vs MrBeast</code>"
    )
    await message.answer(text, reply_markup=main_menu)


# ── Button handlers ────────────────────────────────────────────────────────
@router.message(F.text == "ℹ️ Help")
async def btn_help(message: Message, state: FSMContext):
    await state.clear()
    await cmd_welcome(message, state)


@router.message(F.text.in_({"🎥 VODs", "🎬 Shorts"}))
async def btn_compare_start(message: Message, state: FSMContext):
    mode = "Shorts" if message.text == "🎬 Shorts" else "VODs"
    await state.set_state(CompareStates.waiting_for_channels)
    await state.update_data(mode=mode)

    cancel_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Cancel")]],
        resize_keyboard=True,
    )
    await message.answer(
        f"🔎 Send me the channel names to compare (<b>{mode}</b>).\n\n"
        "<i>Separate with</i> <code>vs</code> <i>or</i> <code>,</code>\n"
        "<i>Example:</i> <code>PewDiePie vs MrBeast</code>",
        reply_markup=cancel_kb,
    )


@router.message(CompareStates.waiting_for_channels, F.text == "❌ Cancel")
async def btn_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("👌 Cancelled.", reply_markup=main_menu)


@router.message(CompareStates.waiting_for_channels)
async def on_channels_received(message: Message, state: FSMContext, db: Database, client: YoutubeClient):
    """Process channel names sent after tapping a Compare button."""
    data = await state.get_data()
    mode = data.get("mode", "VODs")
    await state.clear()

    # Parse channel names from the raw text (reuse existing separator logic)
    raw = message.text.strip()
    channels = _parse_raw_channels(raw)

    if not channels:
        await message.answer("Please provide at least one channel name.", reply_markup=main_menu)
        return

    # Delegate to the shared compare logic
    await _run_compare(message, db, client, channels, mode)


def _parse_raw_channels(text: str) -> list[str]:
    """Split raw user text into channel names using vs / , / spaces."""
    if "," in text:
        return [p.strip() for p in text.split(",") if p.strip()]
    if re.search(r'\s+vs\s+', text, re.IGNORECASE):
        return [p.strip() for p in re.split(r'\s+vs\s+', text, re.IGNORECASE) if p.strip()]
    return [p for p in text.split() if p.strip()]

async def _do_compare(service: ChannelService, args: list[str], valid_channels, mode: str):
    """Resolve channels and fetch data. Returns (valid_channels, missing_channels, results)."""
    resolve_tasks = [service.resolve_channel(name) for name in args]
    resolved_results = await asyncio.gather(*resolve_tasks)

    valid_channels = [r for r in resolved_results if r is not None]
    missing_channels = [args[i] for i, r in enumerate(resolved_results) if r is None]

    if not valid_channels:
        return valid_channels, missing_channels, []

    fetch_tasks = [
        service.fetch_data_for_channel(c_id, c_title, mode)
        for c_id, c_title, _ in valid_channels
    ]
    results = await asyncio.gather(*fetch_tasks)
    return valid_channels, missing_channels, results


@router.message(Command("compare"))
async def cmd_compare(message: Message, db: Database, client: YoutubeClient):
    args, initial_mode = parse_compare_args(message.text)
    if not args:
        await message.answer(
            "Usage: /compare channel1 vs channel2\nAdd <code>-s</code> for Shorts.",
            reply_markup=main_menu,
        )
        return

    await _run_compare(message, db, client, args, initial_mode)


# ── Shared compare logic (used by both /compare and button flow) ───────────
async def _run_compare(message: Message, db: Database, client: YoutubeClient, args: list[str], mode: str):
    service = ChannelService(db, client)

    # Send initial status
    status_msg = await message.answer(f"🔍 Searching for {len(args)} channel(s)…")

    # Show typing action
    async with ChatActionSender.typing(bot=message.bot, chat_id=message.chat.id):
        try:
            results_data = await asyncio.wait_for(
                _do_compare(service, args, valid_channels=None, mode=mode),
                timeout=30.0,
            )
        except asyncio.TimeoutError:
            await status_msg.edit_text("❌ Request timed out. Please try again.")
            logging.error("Compare operation timed out after 30s")
            return

        valid_channels, missing_channels, results = results_data

        if not valid_channels:
            await status_msg.edit_text("❌ No valid channels found.", reply_markup=None)
            return

        reports = [r[0] for r in results]
        all_videos_data = []
        for i, (_, videos) in enumerate(results):
            all_videos_data.append({
                'title': valid_channels[i][1],
                'videos': videos,
            })

        # Save state for this message
        state_data = [{'id': c_id, 'title': c_title} for c_id, c_title, _ in valid_channels]
        await db.save_message_state(message.chat.id, status_msg.message_id, state_data)

        # Construct response
        full_response_parts = reports
        if missing_channels:
            full_response_parts.append("\n⚠️ " + html.bold("Not found: ") + ", ".join(missing_channels))

        full_response = "\n\n".join(full_response_parts)

        # Generate chart if more than 1 channel
        chart_bytes = None
        if len(valid_channels) > 1:
            try:
                chart_bytes = generate_comparison_chart(all_videos_data)
            except Exception:
                pass

        # Edit the status message with result
        current_mode = mode
        parts = split_text(full_response)

        if not parts:
            await status_msg.delete()
            return

        await status_msg.edit_text(parts[0], reply_markup=get_keyboard(current_mode) if len(parts) == 1 else None)

        # Send remaining parts
        for i, part in enumerate(parts[1:], 1):
            is_last = i == len(parts) - 1
            last_msg = await message.answer(part, reply_markup=get_keyboard(current_mode) if is_last else None)
            if is_last:
                await db.save_message_state(message.chat.id, last_msg.message_id, state_data)

        # Send chart
        if chart_bytes:
            await message.answer_photo(
                BufferedInputFile(chart_bytes, filename="chart.png"),
                caption="📊 View Comparison",
            )

@router.callback_query(F.data.startswith("mode:"))
async def on_mode_switch(callback: CallbackQuery, db: Database, client: YoutubeClient):
    target_mode = "Shorts" if callback.data == "mode:short" else "VODs"
    message = callback.message

    # Retrieve state from DB
    channel_ids = await db.get_message_state(message.chat.id, message.message_id)

    if not channel_ids:
        await callback.answer("Session expired or invalid.", show_alert=True)
        return

    await callback.answer(f"Switching to {target_mode}...")

    service = ChannelService(db, client)
    channels_data = channel_ids

    async with ChatActionSender.typing(bot=message.bot, chat_id=message.chat.id):
        tasks = []
        titles = []
        for c_data in channels_data:
            if isinstance(c_data, str):
                c_id = c_data
                c_title = "Channel"
            else:
                c_id = c_data['id']
                c_title = c_data['title']

            titles.append(c_title)
            tasks.append(service.fetch_data_for_channel(c_id, c_title, target_mode))

        results = await asyncio.gather(*tasks)

        reports = [r[0] for r in results]

        # Prepare chart data
        all_videos_data = []
        for i, (_, videos) in enumerate(results):
             all_videos_data.append({
                 'title': titles[i],
                 'videos': videos
             })

        full_response = "\n\n".join(reports)

        chart_bytes = None
        if len(titles) > 1:
            try:
                chart_bytes = generate_comparison_chart(all_videos_data)
            except Exception:
                pass

        parts = split_text(full_response)
        if not parts:
            return

        try:
            # Edit first part
            await message.edit_text(parts[0], reply_markup=get_keyboard(target_mode) if len(parts) == 1 else None)

            # Send others
            for i, part in enumerate(parts[1:], 1):
                is_last = i == len(parts) - 1
                last_msg = await message.answer(part, reply_markup=get_keyboard(target_mode) if is_last else None)
                if is_last:
                    await db.save_message_state(message.chat.id, last_msg.message_id, channels_data)

            # Send chart if available
            if chart_bytes:
                 await message.answer_photo(
                    BufferedInputFile(chart_bytes, filename="chart.png"),
                    caption=f"📊 {target_mode} View Comparison"
                )

        except Exception:
            pass

@router.message()
async def fallback_handler(message: Message):
    await message.answer(
        "I didn't understand that. Tap a button below or use /help.",
        reply_markup=main_menu,
    )
