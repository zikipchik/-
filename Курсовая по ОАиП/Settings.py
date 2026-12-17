class Settings:

    APP_TITLE = "TheBlastFurnace"

    HEDGEHOG_WIDTH = 70
    HEDGEHOG_HEIGHT = 80

    SPEED = 200
    FPS = 60
    ANIM_FPS = 5

    ANIM_COUNTS = {
        "go_down": 3,
        "go_left": 3,
        "go_left_down": 3,
        "go_left_up": 3,
        "go_right": 3,
        "go_right_down": 3,
        "go_right_up": 3,
        "go_up": 3,
        "sleep": 6,
        "stay": 3,
    }

    @staticmethod
    def get_path(status, num):
        return f"png/{status}/eg_{num}.png"

    SOUNDS = (
        "mp3/this-is-a-hedgehog.mp3",
        "mp3/zvuk-yrkanja-ezhika.mp3",
    )

    STATE_SOUNDS = (5, 95)
    CLICK_DISTANCE = 5
    TRIPLE_CLICK_TIME = 0.6
    SLEEP_TIMEOUT = 45

    MOVE_RANGE_X = 500
    MOVE_RANGE_Y = 275

    STATES = ("stay", "run")
    STATE_CHANCES = (30, 70)