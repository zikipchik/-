import asyncio
import math
import random
import time
import flet as ft
import playsound

from Settings import Settings


class Hedgehog:
    """Персонаж на экране: хранит состояние, двигается и издаёт звуки"""

    def __init__(self, page, screen_width, screen_height):
        """Создаёт отображение персонажа и задаёт границы экрана"""
        self.page = page
        self.max_x = screen_width - Settings.HEDGEHOG_WIDTH
        self.max_y = screen_height - Settings.HEDGEHOG_HEIGHT

        self.state = "stay"
        self.last_activity = time.monotonic()
        self.target = None
        self.user_target = False
        self._loop_task = None

        self.last_status = None
        self.last_num = None
        self._idle_state = None
        self._idle_num = None

        self._sprites = {}
        temp = []
        for status, count in Settings.ANIM_COUNTS.items():
            for num in range(1, count + 1):
                img = ft.Image(
                    src=Settings.get_path(status, num),
                    width=Settings.HEDGEHOG_WIDTH,
                    height=Settings.HEDGEHOG_HEIGHT,
                    fit=ft.BoxFit.CONTAIN,
                    opacity=0.0,
                )
                self._sprites[(status, num)] = img
                temp.append(img)

        start_num = random.randint(1, Settings.ANIM_COUNTS.get("stay", 3))
        self._idle_state = "stay"
        self._idle_num = start_num
        self.last_status = "stay"
        self.last_num = start_num
        self._sprites[("stay", start_num)].opacity = 1.0

        self.view = ft.Stack(
            controls=temp,
            width=Settings.HEDGEHOG_WIDTH,
            height=Settings.HEDGEHOG_HEIGHT,
            left=0,
            top=0,
        )

    @property
    def x(self):
        return self.view.left

    @property
    def y(self):
        return self.view.top

    def set_target(self, x, y, is_click=False):
        """Задаёт целевую точку с учётом границ экрана"""
        if is_click:
            self.target = (max(0, min(x, self.max_x)), max(0, min(y, self.max_y)))
            self.user_target = True
            self.state = "run"
        elif not self.user_target:
            self.target = (max(0, min(x, self.max_x)), max(0, min(y, self.max_y)))

    def stop_moving(self):
        """Сбрасывает цель и режим ручного перемещения"""
        self.target = None
        self.user_target = False

    def wake_and_poke(self):
        """Будит персонажа при клике и запускает звук"""
        self.last_activity = time.monotonic()
        if self.state == "sleep":
            self.state = "stay"
        asyncio.create_task(self.play_sound(random.choices(Settings.SOUNDS, weights = Settings.STATE_SOUNDS)[0]))

    async def play_sound(self, src):
        """Проигрывает аудиофайл в отдельном потоке"""
        await asyncio.to_thread(playsound.playsound, src)

    def start(self):
        """Запускает фоновый цикл поведения и движения."""
        self._loop_task = asyncio.create_task(self._run())

    def stop(self):
        """Останавливает фоновый цикл"""
        if self._loop_task and not self._loop_task.done():
            self._loop_task.cancel()

    def get_anim_status(self):
        """Возвращает имя папки кадров по состоянию или направлению движения"""
        if self.state != "run" or not self.target:
            return self.state

        tx, ty = self.target
        dx = tx - self.x
        dy = ty - self.y

        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return "stay"

        angle = math.degrees(math.atan2(dy, dx))
        directions = (
            "go_right",
            "go_right_down",
            "go_down",
            "go_left_down",
            "go_left",
            "go_left_up",
            "go_up",
            "go_right_up",
        )
        index = int(((angle + 22.5) % 360) // 45)
        return directions[index]

    def set_img(self, status, num=None):
        """Переключает кадр"""
        max_num = Settings.ANIM_COUNTS.get(status, 3)

        if status in ("stay", "sleep"):
            if self._idle_state != status or self._idle_num is None:
                self._idle_state = status
                self._idle_num = random.randint(1, max_num)
            num = self._idle_num
        else:
            self._idle_state = None
            self._idle_num = None
            if num is None:
                if status == self.last_status and self.last_num is not None:
                    num = (self.last_num % max_num) + 1
                else:
                    num = 1
            else:
                num = max(1, min(num, max_num))

        if status != self.last_status or num != self.last_num:
            prev_sprite = self._sprites.get((self.last_status, self.last_num))
            next_sprite = self._sprites.get((status, num))

            if prev_sprite and prev_sprite is not next_sprite:
                prev_sprite.opacity = 0.0
            if next_sprite:
                next_sprite.opacity = 1.0

            self.last_status = status
            self.last_num = num
            return True

        return False

    async def _run(self):
        """Обновляет состояние персонажа и плавно перемещает его к цели"""
        dt = 1 / Settings.FPS
        anim_step = max(1, Settings.FPS // Settings.ANIM_FPS)
        tick = 0

        try:
            while True:
                now = time.monotonic()
                dirty = False

                if now - self.last_activity >= Settings.SLEEP_TIMEOUT:
                    self.state = "sleep"
                    self.stop_moving()
                elif tick % Settings.FPS == 0 and not self.user_target:
                    self.state = random.choices(Settings.STATES, weights=Settings.STATE_CHANCES)[0]
                    if self.state == "run":
                        self.set_target(
                            self.x + random.randint(-Settings.MOVE_RANGE_X, Settings.MOVE_RANGE_X),
                            self.y + random.randint(-Settings.MOVE_RANGE_Y, Settings.MOVE_RANGE_Y),
                            is_click=False,
                        )
                    else:
                        self.stop_moving()

                if self.target and self.state != "sleep":
                    tx, ty = self.target
                    dx, dy = tx - self.x, ty - self.y
                    dist = math.hypot(dx, dy)
                    step = Settings.SPEED * dt

                    if dist <= step:
                        self.view.left, self.view.top = tx, ty
                        self.target = None
                        self.user_target = False
                        self.state = "stay"
                    else:
                        self.view.left += dx / dist * step
                        self.view.top += dy / dist * step

                    dirty = True

                if tick % anim_step == 0:
                    if self.set_img(self.get_anim_status()):
                        dirty = True

                if dirty:
                    self.view.update()

                tick += 1
                await asyncio.sleep(dt)
        except asyncio.CancelledError:
            pass