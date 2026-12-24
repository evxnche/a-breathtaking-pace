"""The film's clock.  150 beats a minute, 30 pictures a second: a beat is 12 pictures, a bar is 48, the film is 75 bars = 3600 pictures = 2:00."""
FPS, BPM, SR = 30, 150, 48000
BEAT, BAR, N = 12, 48, 3600
def bar(n, beat=0): return int(round(n * BAR + beat * BEAT))
def sec(n, beat=0): return bar(n, beat) / FPS
# sections, in bars.  three drops, each harder than the last, then silence
OPEN, DROPA, CLOCK, HUSH, DROPB, BUILD, DROPC, SILENCE = 0, 9, 15, 33, 34, 49, 57, 71
# what Kennedy says: where it goes (seconds), where it comes from in the recording (seconds), the words shown
SAY = [
    (0.80, 118.60, 120.42, "no man can fully grasp"),
    (2.80, 121.23, 122.12, "how far"),
    (4.00, 122.56, 124.15, "and how fast we have come"),
    (6.00, 125.36, 126.90, "but condense, if you will,"),
    (7.60, 127.85, 129.62, "the 50,000 years"),
    (9.40, 130.40, 132.16, "of man’s recorded history"),
    (11.40, 133.06, 135.40, "in a time span of but a half a century"),
    (24.00, 149.12, 150.60, "then about ten years ago"),
    (25.55, 152.99, 154.61, "man emerged from his caves"),
    (28.80, 158.20, 159.56, "only five years ago"),
    (30.20, 160.47, 161.60, "man learned to write"),
    (32.00, 168.93, 170.88, "the printing press came this year"),
    (35.20, 171.96, 173.95, "and then less than two months ago"),
    (37.20, 179.08, 179.88, "the steam engine"),
    (40.00, 186.33, 187.20, "last month"),
    (41.00, 187.97, 188.82, "electric lights"),
    (41.90, 189.22, 189.92, "and telephones"),
    (42.70, 190.44, 191.36, "and automobiles"),
    (43.65, 191.79, 192.36, "and airplanes"),
    (44.80, 194.28, 195.40, "only last week"),
    (45.95, 196.33, 197.76, "did we develop penicillin"),
    (47.50, 198.16, 198.87, "and television"),
    (48.30, 199.48, 200.31, "and nuclear power"),
    (49.45, 207.21, 209.60, "… we will have literally reached the stars"),
    (51.74, 210.31, 211.43, "before midnight tonight"),
    (52.95, 212.54, 214.10, "this is a breathtaking pace"),
    (79.20, 933.56, 934.70, "a giant rocket"),
    (80.35, 935.26, 937.18, "more than 300 feet tall"),
    (82.40, 940.18, 941.90, "made of new metal alloys"),
    (84.05, 942.63, 944.40, "some of which have not yet been invented"),
    (86.15, 989.98, 991.80, "then we must be bold"),
    (100.97, 296.973, 299.32, "man, in his quest for knowledge and progress,"),
    (103.30, 299.22, 301.85, "is determined and cannot be deterred"),
]
FAST = 1.065
# NASA's own launch call for Artemis II, 1 April 2026: where it goes, where it comes from (seconds into the broadcast), the words
CALL = [
    (88.00, 20190.92, 20191.37, "four"),
    (88.80, 20191.69, 20192.14, "three"),
    (89.60, 20192.49, 20192.98, "two"),
    (90.40, 20193.37, 20193.84, "one"),
    (91.22, 20194.26, 20195.12, "booster ignition"),
    (92.78, 20195.82, 20196.98, "and liftoff"),
    (98.00, 20201.07, 20203.64, "humanity’s next great voyage begins"),
]
