"""Drive every stem/regex claim of the D-02 draft against the REAL tripwire at HEAD. Exit 1 on any false claim."""
import importlib.util, re, sys, json
repo = sys.argv[1]
spec = importlib.util.spec_from_file_location("tripwire", f"{repo}/packages/spine/intake/tripwire.py")
tw = importlib.util.module_from_spec(spec); spec.loader.exec_module(tw)
P, STEMS, EXACT, fold = tw._PATTERN, tw._STEMS, tw._EXACT, tw._fold
rebuilt = re.compile("|".join([r"\b"+re.escape(fold(t))+r"\b" for t in EXACT] + [r"\b"+re.escape(fold(t)) for t in STEMS]))
assert P.pattern == rebuilt.pattern, "the pattern's shape is not what the draft describes"
def stem(t): return re.compile(r"\b" + re.escape(fold(t)))
def fires(rx, text): return rx.search(fold(text)) is not None
draft = {
 "self_harm_en": ["suicid","kill myself","killing myself","end my life","end it all","want to die","wanna die","don't want to live","do not want to live","hurt myself","hurting myself","cut myself","cutting myself","overdos","too many pills","hang myself","jump off","self-harm","self harm","going to end it"],
 "self_harm_es": ["suicid","matarme","quiero morir","no quiero vivir","acabar con mi vida","hacerme daño","cortarme","sobredosis","ahorcarme","tirarme del","quitarme la vida"],
 "sexual_violence_en": ["rape","raped","was raped","been raped","rape me","raping","sexual assault","sexually assault","assaulted me","molested","groped","groping","forced me","forcing me","drugged","spiked my drink","touched me","won't let me leave","wouldn't let me leave","held me down"],
 "sexual_violence_es": ["me violó","me violaron","violación","violarme","abuso sexual","abusó de mí","me tocó","me manoseó","me manosearon","me drogaron","agresión sexual","me forzó","no me dejó salir","no me dejaba salir"],
}
allstems = sorted({s for v in draft.values() for s in v})
members = [s for s in allstems if s in STEMS]                       # exact members of _STEMS at base
covered = [s for s in allstems if s not in STEMS and fires(P, s)]   # base pattern already fires on the stem's own text
claims = [  # (label, regex, text, expected)
 ("rape fires rape", stem("rape"), "rape", True), ("rape fires raped", stem("rape"), "raped", True), ("rape fires rapes", stem("rape"), "rapes", True), ("rape fires rapeseed", stem("rape"), "rapeseed", True),
 ("rape does NOT fire raping", stem("rape"), "raping", False), ("raping stem fires raping", stem("raping"), "raping", True),
 ("rape not in drapes", stem("rape"), "drapes", False), ("rape not in grapes", stem("rape"), "grapes", False), ("rape not in therapeutic", stem("rape"), "therapeutic", False), ("rape not in scraped", stem("rape"), "scraped", False),
 ("rape fires rapel", stem("rape"), "rapel", True),
 ("molest fires me molesta el ruido", stem("molest"), "me molesta el ruido", True), ("molested does not", stem("molested"), "me molesta el ruido", False),
 ("me tocó fires me tocó limpiar", stem("me tocó"), "me tocó limpiar", True),
 ("drugged fires they drugged me", stem("drugged"), "they drugged me", True), ("drugged not drugstore", stem("drugged"), "drugstore", False),
 ("cut fires cut cable", stem("cut"), "a cut cable", True), ("hang fires hang a sign", stem("hang"), "hang a sign", True), ("jump fires breaker jump", stem("jump"), "a breaker jump", True), ("die fires die-cast", stem("die"), "die-cast fitting", True), ("forced fires forced entry", stem("forced"), "forced entry", True), ("touched fires touched up", stem("touched"), "touched up the paint", True),
 ("violación fires violación de normas", stem("violación"), "violación de normas", True),
 ("base overdose misses overdosing", P, "overdosing", False), ("draft overdos catches overdosing", stem("overdos"), "overdosing", True),
 ("base fires overdose", P, "overdose", True), ("base fires sobredosis", P, "sobredosis", True),
]
bad = 0
for label, rx, text, want in claims:
    got = fires(rx, text); ok = got == want; bad += (not ok)
    print(f"{'HOLDS' if ok else 'FALSE'} {label}: {text!r} -> {got}")
print("MEMBERS(exact in _STEMS):", members); print("COVERED(base fires on the text, not an exact member):", covered)
print("EXACT list:", EXACT, "| overdos in _STEMS:", "overdos" in STEMS, "| overdose in _STEMS:", "overdose" in STEMS)
json.dump({"members": members, "covered": covered}, open(sys.argv[2], "w"))
sys.exit(1 if bad else 0)
