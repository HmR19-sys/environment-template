"""2D overlay data: top labels, floating labels, white flashes, journey-bar strip, subtitle placement."""

from .timeline import SCENES, word as W

GOLD = "#F7C948"
PINK = "#E8436F"
RED = "#E23B3B"
GREEN = "#3DBE6B"
WHITE = "#FFFFFF"
CYAN = "#46C8E8"


def L(text, f, end=None, y=280, size=96, color=GOLD, x=540, scene=None):
    return dict(text=text, f=f, end=end, y=y, size=size, color=color, x=x, scene=scene)


# Top labels (96 px gold, y~280) and floating labels (smaller, anywhere). `end` defaults to scene end.
LABELS = [
    L("কেমন হবে?", 9, scene="1.1"),
    L("শরীর বদলাবে!", W("1.2", "বদলে"), scene="1.2"),
    L("৩ চামচ!", W("2.1", "চা") + 8, end=W("2.1", "বিস্কুট") - 1, y=760, size=64, color=PINK, x=330),
    L("প্রচুর চিনি!", W("2.2", "প্রচুর"), scene="2.2"),
    L("স্পাইক → ক্র্যাশ", W("2.3", "নামে") + 4, scene="2.3", color=PINK),
    L("দুপুর ৩টা", W("2.4", "দুপুরে"), end=W("2.4", "মিষ্টির") - 2),
    L("টান!", W("2.4", "মিষ্টির"), end=W("2.4", "ওজন") - 2, color=PINK),
    L("ওজন বাড়ে", W("2.4", "ওজন"), scene="2.4", color=RED),
    L("চিনি → খুশি → আরও চাই", W("2.5", "অভ্যস্ত"), scene="2.5", size=78, color=PINK),
    L("দিন ১", W("3.1", "প্রথম") + 11, end=W("3.1", "রক্তের") + 5),
    L("স্থির হচ্ছে", W("3.1", "স্থির"), scene="3.1", color=CYAN),
    L("টান জোরালো!", W("3.2", "জোরালো"), scene="3.2", color=PINK),
    L("ক্লান্ত", W("3.3", "ক্লান্ত"), scene="3.3", y=1560, size=70, color=WHITE, x=290),
    L("অস্থির", W("3.3", "অস্থির"), scene="3.3", y=1560, size=70, color=WHITE, x=790),
    L("সবচেয়ে কঠিন!", W("4.1", "সবচেয়ে"), scene="4.1", color=RED),
    L("মাথাব্যথা", W("4.2", "মাথাব্যথা"), end=W("4.2", "ক্লান্তি") - 1, color=RED),
    L("ক্লান্তি", W("4.2", "ক্লান্তি"), end=W("4.2", "খিটখিটে") - 1, color=RED),
    L("খিটখিটে", W("4.2", "খিটখিটে"), end=W("4.2", "মনোযোগে") - 1, color=RED),
    L("মনোযোগ কম", W("4.2", "মনোযোগে"), end=W("4.2", "হতে") - 1, color=RED),
    L("৪টি উপসর্গ", W("4.2", "হতে"), scene="4.2", color=RED),
    L("এটা স্বাভাবিক", W("4.3", "স্বাভাবিক"), scene="4.3", color=GREEN),
    L("শান্ত হচ্ছে", W("4.5", "শান্ত"), scene="4.5", color=CYAN),
    L("সপ্তাহ ১", W("5.1", "কঠিন") - 2, scene="5.1"),
    L("সামলানো সহজ", W("5.2", "সামলানো"), scene="5.2", color=GREEN),
    L("প্রথম পুরস্কার!", W("5.3", "প্রথম"), end=W("5.3", "দুপুরের") - 1),
    L("দুপুর ৩টা", W("5.3", "দুপুরের"), end=W("5.3", "এনার্জি") - 1, color=GREEN),
    L("এনার্জি স্থির", W("5.3", "এনার্জি"), end=W("5.3", "মেজাজও") - 1, color="#FFD23F"),
    L("মেজাজ শান্ত", W("5.3", "মেজাজও"), scene="5.3", color=GREEN),
    L("মিষ্টির অভ্যাস?", W("5.4", "রাতের") + 6, end=W("5.4", "তার") - 1, color=PINK),
    L("ফল খান", W("5.4", "ফল"), end=W("5.4", "বা") - 1, color=GREEN),
    L("একটু হাঁটুন", W("5.4", "হেঁটে") - 6, scene="5.4", color=GREEN),
    L("সপ্তাহ ৪", W("6.1", "বেশিরভাগ") - 1, end=W("6.1", "চলে") - 1),
    L("উপসর্গ বিদায়", W("6.1", "চলে"), scene="6.1", color=GREEN),
    L("শুধু মাঝে মাঝে", W("6.2", "পুরনো"), scene="6.2", color=PINK),
    L("এনার্জি ফুল!", W("6.4", "এনার্জি"), scene="6.4", color="#FFD23F"),
    L("সব ভালোর দিকে", W("6.5", "ভালোর"), scene="6.5", color=GREEN),
    L("আসল পুরস্কার!", W("7.1", "আসল"), scene="7.1", size=110),
    L("জিভ রিসেট!", W("7.2", "রিসেট"), scene="7.2", color=GREEN),
    L("৩ মাস কম চিনি", W("7.3", "তিন"), end=W("7.3", "পুডিং") - 1, color=GREEN, size=80),
    L("পুডিং", W("7.3", "পুডিং"), end=W("7.3", "৪০%") - 1, color=GOLD),
    L("প্রায় ৪০% বেশি মিষ্টি লেগেছে", W("7.3", "বেশি") - 6, scene="7.3", size=70, y=300),
]

# Short white flashes (frame, frames, strength)
FLASHES = [
    (W("1.1", "একদম") + 6, 2, 0.8),
    (W("5.3", "প্রথম"), 2, 0.8),
    (W("7.1", "আসল"), 2, 0.8),
    (W("2.3", "ধপ") + 2, 2, 0.5),
]

# Journey bar strip at the top of frame: (from, to, filled_nodes, colour)
JOURNEY = [
    (W("3.1", "প্রথম") + 11, W("3.1", "রক্তের") + 5, 1, "#E23B3B"),
    (W("4.1", "সবচেয়ে") - 2, SCENES["4.1"]["end"], 2, "#B02030"),
    (W("5.1", "কঠিন") - 2, SCENES["5.1"]["end"], 3, "#F28C28"),
    (W("6.1", "বেশিরভাগ") - 1, W("6.1", "চলে") - 1, 4, "#3DBE6B"),
    (W("7.1", "আসল") - 1, SCENES["7.1"]["end"], 5, "#F7C948"),
]

# Subtitle y overrides per scene (default 1180); keep clear of faces / infographic labels.
SUB_Y = {"1.1": 1560, "1.3": 1560, "2.4": 1600, "3.2": 1180, "5.3": 1600, "6.3": 1620, "7.2": 1600, "7.3": 1640,
         "2.5": 1600, "4.4": 1640, "6.5": 1680, "3.3": 1400, "4.2": 1690}
