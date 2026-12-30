"""Demo only: opens the event editor from the app, saves, reads the calendar back."""
import sys, time
from pathlib import Path
import smoke
from smoke import adb, shell, see, tap, nodes, named, find, Failed

smoke.APP = "dev.nilk.plugins"
OUT = Path("out"); OUT.mkdir(exist_ok=True)

def shot(name): (OUT / f"{name}.png").write_bytes(adb("exec-out", "screencap", "-p", check=False))

def texts(): return [n.get("text") or n.get("content-desc") for n in nodes() if n.get("text") or n.get("content-desc")]

def query(): return shell("content query --uri content://com.android.calendar/events "
                          "--projection title:dtstart:dtend:eventTimezone:allDay:eventLocation:description")

def welcome():
    """Taps through the calendar app's first-run screens."""
    for _ in range(10):
        for label in ("Allow", "Got it", "Skip", "next page", "Next", "OK"):
            n = next((n for n in nodes() if named(label)(n)), None)
            if n is not None: print("welcome:", label, texts(), flush=True); tap(n); time.sleep(3); break
        else: break

def crash():
    """The stock calendar of this image crashes on INSERT and takes our activity with it."""
    for _ in range(2):
        tap(see("Dentist")); time.sleep(5)
        shell("am", "start", "-W", "-n", f"{smoke.APP}/dev.nilk.NilkActivity"); time.sleep(2)
        print("after a crash:", texts(), flush=True)
        if named("Answer: busy") and any(named("Answer: busy")(n) for n in nodes()): raise Failed("stuck on busy")
    starts = adb("logcat", "-d").decode(errors="replace").count("act=android.intent.action.INSERT")
    print("editor launches:", starts, flush=True)
    if starts < 2: raise Failed("the second call didn't open the editor")

def save(button, name):
    tap(see(button))
    time.sleep(6)
    welcome()
    print(name, "editor shows:", texts(), flush=True)
    shot(name)
    tap(find("Save", lambda: lambda n: (n.get("text") or n.get("content-desc")).lower() in ("save", "done")))
    time.sleep(3)
    shot(name + "-after")
    for _ in range(3):
        if any(n.get("package") == smoke.APP for n in nodes()): break
        shell("input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
    print(name, "app shows:", texts(), flush=True)
    shot(name + "-app")

def main():
    shell("settings put system time_12_24 24", check=False)
    print(shell("getprop persist.sys.timezone"), shell("pm list packages calendar"), flush=True)
    print(shell("content insert --uri 'content://com.android.calendar/calendars?caller_is_syncadapter=true&account_name=me&account_type=LOCAL'"
        " --bind account_name:s:me --bind account_type:s:LOCAL --bind name:s:me --bind calendar_displayName:s:Me"
        " --bind calendar_color:i:-14575885 --bind calendar_access_level:i:700 --bind ownerAccount:s:me"
        " --bind visible:i:1 --bind sync_events:i:1", check=False))
    adb("install", sys.argv[1]); adb("logcat", "-c")
    shell("am", "start", "-W", "-n", f"{smoke.APP}/dev.nilk.NilkActivity")
    see("Dentist"); shot("app")
    tap(see("Bad zone")); see("Answer: unknown_time_zone"); print("ok bad zone", flush=True)
    if "com.google.android.calendar" not in shell("pm list packages calendar"):
        crash(); return 0
    shell("monkey -p com.google.android.calendar -c android.intent.category.LAUNCHER 1"); time.sleep(8)
    welcome(); print("calendar:", texts(), flush=True); shot("google")
    shell("am", "start", "-W", "-n", f"{smoke.APP}/dev.nilk.NilkActivity"); time.sleep(2)
    failed = 0
    for button, name in (("Dentist", "dentist"), ("Tokyo call", "tokyo"), ("Trip", "trip")):
        try: save(button, name)
        except Failed as e: failed = 1; print("FAIL", name, e, texts(), flush=True); shot(name + "-failed"); shell("am", "start", "-n", f"{smoke.APP}/dev.nilk.NilkActivity")
    print(query())
    (OUT / "logcat.txt").write_bytes(adb("logcat", "-d", check=False))
    return failed

sys.exit(main())
