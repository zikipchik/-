import asyncio
import time
import tkinter as tk
import flet as ft
from pynput import mouse

from Hedgehog import Hedgehog
from Settings import Settings


def get_screen_size():
    """Возвращает ширину и высоту основного экрана"""
    root = tk.Tk()
    root.withdraw()
    size = root.winfo_screenwidth(), root.winfo_screenheight()
    root.destroy()
    return size


def setup_mouse(hero: Hedgehog, loop: asyncio.AbstractEventLoop):
    """Запускает глобальный слушатель кликов мыши и возвращает его"""
    count = 0
    first_time = 0.0
    anchor_x = 0
    anchor_y = 0

    def handle_click(x, y):
        nonlocal count, first_time, anchor_x, anchor_y
        now = time.monotonic()
        hero.last_activity = now

        if (
            hero.x <= x <= hero.x + Settings.HEDGEHOG_WIDTH
            and hero.y <= y <= hero.y + Settings.HEDGEHOG_HEIGHT
        ):
            hero.wake_and_poke()
            return

        if (
            count == 0
            or now - first_time > Settings.TRIPLE_CLICK_TIME
            or (abs(x - anchor_x) > Settings.CLICK_DISTANCE or abs(y - anchor_y) > Settings.CLICK_DISTANCE)
        ):
            count = 1
            first_time = now
            anchor_x, anchor_y = x, y
        else:
            count += 1

        if count == 3:
            hero.set_target(
                x - Settings.HEDGEHOG_WIDTH / 2,
                y - Settings.HEDGEHOG_HEIGHT / 2,
                is_click=True,
            )
            count = 0

    def on_click(x, y, button, pressed):
        """Передаёт левый клик мыши в event loop"""
        if pressed and button == mouse.Button.left:
            loop.call_soon_threadsafe(handle_click, x, y)

    listener = mouse.Listener(on_click=on_click)
    listener.start()
    return listener


async def main(page: ft.Page):
    """Настраивает прозрачное окно и запускает персонажа и ввод"""
    win_w, win_h = get_screen_size()

    page.title = Settings.APP_TITLE
    page.padding = 0
    page.bgcolor = ft.Colors.TRANSPARENT

    page.window.width = win_w
    page.window.height = win_h
    page.window.left = 0
    page.window.top = 0
    page.window.frameless = True
    page.window.title_bar_hidden = True
    page.window.always_on_top = True
    page.window.ignore_mouse_events = True
    page.window.bgcolor = ft.Colors.TRANSPARENT

    async def window_event(e: ft.WindowEvent):
        if e.type == ft.WindowEventType.MINIMIZE:
            page.window.minimized = False
            page.window.always_on_top = True
            page.update()

    page.window.on_event = window_event



    hero = Hedgehog(page, win_w, win_h)
    page.add(ft.Stack([hero.view], expand=True))
    page.update()

    listener = setup_mouse(hero, asyncio.get_running_loop())
    hero.start()

    async def on_disconnect():
        listener.stop()
        hero.stop()

    page.on_disconnect = on_disconnect


if __name__ == "__main__":
    ft.run(main)