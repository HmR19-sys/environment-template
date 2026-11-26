#!/usr/bin/env python3
"""Voiceover timing -> timing.json, which scene.html reads.

    python3 timing.py audio/sugar.asr.json audio/sugar.mp3 > timing.json

The .asr.json comes from faster-whisper (see README). Whisper writes Bangla in
Devanagari, so the subtitle text always comes from SCRIPT below; only the
times come from the recognizer. Sentence i of the script is matched to
recognizer segment i, in order.

Sentences the voiceover does not reach yet are timed at the narrator's
measured pace and marked "estimated": true.
"""
import json
import subprocess
import sys

# One entry per spoken sentence, in order.  Each entry: (text, splits).
# splits: subtitle breaks inside the sentence, as (text_of_part, recognizer_word_index)
# for every part after the first; the part starts at that word's start time.
SCRIPT = [
    # 1 hook
    ("কেমন হবে, যদি আজ থেকে চিনি খাওয়া একদম বন্ধ করে দেন?", [("চিনি খাওয়া একদম বন্ধ করে দেন?", 5)]),
    ("মাত্র তিন মাসে আপনার শরীর বদলে যেতে পারে।", []),
    ("চলুন দেখি!", []),
    # 2 problem
    ("চা, বিস্কুট, কোল্ড ড্রিংক, মিষ্টি।", []),
    ("না জেনেই আমরা প্রতিদিন প্রচুর চিনি খাই।", []),
    ("রক্তে সুগার হঠাৎ বাড়ে, আবার ধপ করে নামে।", [("আবার ধপ করে নামে।", 4)]),
    ("তাই দুপুরে ঝিমুনি, বারবার মিষ্টির টান, ওজন বাড়া।", [("বারবার মিষ্টির টান, ওজন বাড়া।", 3)]),
    ("মস্তিষ্ক চিনির এই খুশিতে অভ্যস্ত হয়ে গেছে।", []),
    # 3 day one
    ("প্রথম দিন রক্তের সুগার স্থির হতে শুরু করে।", []),
    ("কিন্তু মিষ্টির টান হবে জোরালো।", []),
    ("কারও একটু ক্লান্ত বা অস্থির লাগতে পারে।", []),
    # 4 day three
    ("তৃতীয় দিন সবচেয়ে কঠিন।", []),
    ("মাথাব্যথা, ক্লান্তি, খিটখিটে মেজাজ, মনোযোগে ঘাটতি হতে পারে।", [("মনোযোগে ঘাটতি হতে পারে।", 6)]),
    ("ভয় পাবেন না, এটা স্বাভাবিক।", []),
    ("প্রচুর পানি খান, প্রতি বেলায় প্রোটিন রাখুন, ভালো করে ঘুমান।", [("প্রতি বেলায় প্রোটিন রাখুন,", 3), ("ভালো করে ঘুমান।", 7)]),
    ("ভালো খবর হলো, এর মধ্যেই ব্লাড সুগার শান্ত হতে শুরু করেছে।", [("এর মধ্যেই ব্লাড সুগার শান্ত হতে শুরু করেছে।", 3)]),
    # 5 week one
    ("এক সপ্তাহে কঠিন ধাপটা কাটতে থাকে।", []),
    ("মিষ্টির টান থাকে, তবে সামলানো সহজ হয়।", []),
    ("আর প্রথম পুরস্কারটা টের পাবেন এখানেই:", []),
    ("দুপুরের সেই ঝিমুনি কমে আসে, এনার্জি সারাদিন বেশি স্থির থাকে,", [("এনার্জি সারাদিন বেশি স্থির থাকে,", 5)]),
    ("মেজাজও শান্ত হয়।", []),
    ("রাতের খাবারের পর মিষ্টির অভ্যাস?", []),
    ("তার বদলে একটা ফল খান বা একটু হেঁটে আসুন।", []),
    # 6 month one
    ("এক মাসে বেশিরভাগ উপসর্গ চলে যায়।", []),
    ("মিষ্টির টান আসে শুধু স্ট্রেসে বা পুরনো অভ্যাসের সময়ে।", [("বা পুরনো অভ্যাসের সময়ে।", 5)]),
    ("খুব মিষ্টি খাবার এখন বেশি মিষ্টি লাগে।", []),
    ("এনার্জি আর মন স্থির থাকে।", []),
    ("ব্লাড সুগার, কোলেস্টেরল আর ব্লাড প্রেশারও ভালোর দিকে যায়।", [("আর ব্লাড প্রেশারও ভালোর দিকে যায়।", 3)]),
    # 7 month three
    ("আর তিন মাস পর আসে আসল পুরস্কার।", []),
    ("জিভ পুরো রিসেট হয়ে যায়।", []),
    ("এক গবেষণায় দেখা গেছে, তিন মাস কম চিনি খাওয়ার পর পুডিং প্রায় ৪০% বেশি মিষ্টি লেগেছে।",
     [("তিন মাস কম চিনি খাওয়ার পর", 4), ("পুডিং প্রায় ৪০% বেশি মিষ্টি লেগেছে।", 10)]),
    ("ওজন সামলানো সহজ হয়, বিশেষ করে পেটের চারপাশে।", [("বিশেষ করে পেটের চারপাশে।", 4)]),
    ("ডায়াবেটিস আর হৃদরোগের ঝুঁকি কমে।", []),
    ("ত্বক পরিষ্কার হয়, ঘুম আর হজম ভালো হয়।", []),
    ("আর এটা আর কষ্ট মনে হয় না।", []),
    ("এটাই হয়ে যায় আপনার নতুন স্বাভাবিক।", []),
    # 8 ending
    ("সবার সময় একরকম নয়। তবে মোটামুটি এমন:", []),
    ("প্রথম তিন দিন কঠিন, এক মাসে অভ্যস্ত, তিন মাসে বদলে যাওয়া।",
     [("এক মাসে অভ্যস্ত,", 4), ("তিন মাসে বদলে যাওয়া।", 7)]),
    ("আজ থেকেই শুরু করবেন?", []),
    ("কমেন্টে লিখুন \"শুরু\"।", []),
]

PAUSE = 0.45      # gap between estimated sentences, the narrator's median


def nchars(s):
    return sum(1 for c in s if not c.isspace() and c not in ',।?!:"')


def audio_len(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def main():
    asr = json.load(open(sys.argv[1]))
    alen = audio_len(sys.argv[2]) if len(sys.argv) > 2 else None
    n = min(len(asr), len(SCRIPT))
    if len(asr) > len(SCRIPT):
        print(f'warning: {len(asr)} recognizer segments but {len(SCRIPT)} script sentences', file=sys.stderr)
    # speaking pace from the recorded part: characters per second of speech
    spoken = sum(nchars(SCRIPT[i][0]) for i in range(n))
    secs = sum(asr[i]['end'] - asr[i]['start'] for i in range(n))
    cps = spoken / secs
    cues = []
    for i, (text, splits) in enumerate(SCRIPT):
        if i < n:
            seg = asr[i]
            s, e = seg['start'], seg['end']
            words = [round(w[0], 3) for w in seg['words']]
            est = False
        else:
            s = cues[-1]["e"] + PAUSE
            e = s + nchars(text) / cps
            words = None
            est = True
        parts = []
        rest = text
        cut_times = []
        for ptext, wi in splits:
            k = rest.find(ptext)
            if k <= 0:
                sys.exit(f'split "{ptext}" not found in "{text}"')
            parts.append(rest[:k].strip())
            rest = rest[k:]
            if words:
                cut_times.append(words[min(wi, len(words) - 1)])
            else:  # estimated: place by character share
                cut_times.append(s + (e - s) * (len(text) - len(rest)) / len(text))
        parts.append(rest.strip())
        starts = [s] + cut_times
        subs = [{'t': ptext, 's': round(st, 3)} for ptext, st in zip(parts, starts)]
        cues.append({'i': i, 'text': text, 's': round(s, 3), 'e': round(e, 3), 'words': words, 'subs': subs, 'estimated': est})
    out = {'audio_len': alen, 'chars_per_sec': round(cps, 2), 'cues': cues,
           'end': round(cues[-1]['e'] + 2.6, 3)}
    if any(c['estimated'] for c in cues):
        first = next(c for c in cues if c['estimated'])
        print(f'note: sentences {first["i"]}+ are past the end of the voiceover; timed at {cps:.1f} chars/s', file=sys.stderr)
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
