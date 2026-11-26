# ============================================================
#  STAR! Rejoin Roblox — Termux Edition v1.0
#  Built by Olivia — https://discord.gg/ojailbreaks
#  Built by ☠ SYSTEM BREACHED ☠ —◥꧁ SHΔDØW HΛCKΞR ꧂◤
#  pip install psutil requests discord-webhook
#  ไม่ต้องการ pyautogui / pygetwindow
# ============================================================

import os, sys, time, json, threading, subprocess
from datetime import datetime
from pathlib import Path

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    print("WARNING: pip install psutil")

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("WARNING: pip install requests")

try:
    from discord_webhook import DiscordWebhook, DiscordEmbed
    HAS_DISCORD = True
except ImportError:
    HAS_DISCORD = False

# ── config ───────────────────────────────────────────────────
CFG_DIR  = Path.home() / ".star"
CFG_FILE = CFG_DIR / "rejoin_cfg.json"
LOG_FILE = CFG_DIR / "rejoin.log"
ACC_DIR  = CFG_DIR / "accounts"
CFG_DIR.mkdir(exist_ok=True)
ACC_DIR.mkdir(exist_ok=True)

DEFAULT = {
    "webhook_url":              "",
    "game_id":                  "",
    "vip_servers":              [],
    "rejoin_interval":          30,
    "close_every_minutes":      0,
    "webhook_capture_interval": 300,
    "fps_cap":                  60,
    "graphics_level":           5,
    "mute_roblox":              False,
    "auto_small_screen":        False,
    "auto_hide_screen":         False,
    "auto_sort_screen":         False,
    "multi_instance":           1,
    "active_account":           "default",
    "join_low_server":          False,
}

def load_cfg():
    if CFG_FILE.exists():
        with open(CFG_FILE, encoding="utf-8") as f:
            d = json.load(f)
        for k, v in DEFAULT.items():
            d.setdefault(k, v)
        return d
    return DEFAULT.copy()

def save_cfg(c):
    with open(CFG_FILE, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=2, ensure_ascii=False)

cfg = load_cfg()

# ── colors ───────────────────────────────────────────────────
R="\033[91m"; Y="\033[93m"; G="\033[92m"; C="\033[96m"
M="\033[95m"; W="\033[1;37m"; D="\033[2m"; X="\033[0m"
BOLD="\033[1m"

def ts():     return datetime.now().strftime("%H:%M:%S")
def log(m,l="INFO"):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}][{l}] {m}"
    with open(LOG_FILE,"a",encoding="utf-8") as f: f.write(line+"\n")

def ok(m):   print(f"{G}  ✓ {m}{X}"); log(m,"OK")
def err(m):  print(f"{R}  ✗ {m}{X}"); log(m,"ERR")
def info(m): print(f"{C}  ● {m}{X}")
def warn(m): print(f"{Y}  ⚠ {m}{X}"); log(m,"WARN")
def ask(m):  return input(f"{M}  ▶ {m}: {X}").strip()

# ── discord ──────────────────────────────────────────────────
def discord_send(msg, title="STAR! Rejoin", color="00ff41"):
    if not cfg["webhook_url"]: return
    if HAS_DISCORD:
        try:
            wh = DiscordWebhook(url=cfg["webhook_url"])
            em = DiscordEmbed(title=title, description=msg, color=color)
            em.set_timestamp()
            em.set_footer(text="STAR! Built by Olivia — discord.gg/ojailbreaks")
            wh.add_embed(em)
            wh.execute()
            return
        except: pass
    # fallback: raw requests
    if HAS_REQUESTS:
        try:
            requests.post(cfg["webhook_url"],
                json={"embeds":[{"title":title,"description":msg,"color":int(color,16)}]},
                timeout=8)
        except Exception as e:
            warn(f"Webhook error: {e}")

def discord_raw(msg):
    if not cfg["webhook_url"] or not HAS_REQUESTS: return
    try:
        requests.post(cfg["webhook_url"],
            json={"content": f"🌟 STAR! | {msg}"},
            timeout=8)
    except: pass

# ── roblox launch (Android / Termux) ─────────────────────────
def launch_roblox(place_id=None, vip_link=None):
    pid  = place_id or cfg["game_id"]
    url  = vip_link or (f"roblox://experiences/start?placeId={pid}" if pid else "")
    if not url:
        err("ไม่มี game_id — ตั้งค่าที่ Settings ก่อน"); return False
    info(f"Launching: {url}")
    cmds = [
        ["am","start","-a","android.intent.action.VIEW","-d",url,"com.roblox.client"],
        ["am","start","-a","android.intent.action.VIEW","-d",url],
    ]
    for cmd in cmds:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                ok("Roblox launched"); log(f"Launch: {url}"); return True
        except FileNotFoundError:
            # am ไม่มีใน PATH → ลอง termux-open
            break
        except Exception as e:
            warn(str(e))
    # termux-open fallback
    try:
        subprocess.Popen(["termux-open-url", url])
        ok("Launched via termux-open-url"); return True
    except Exception as e:
        err(f"Launch failed: {e}"); return False

def roblox_running():
    if HAS_PSUTIL:
        for p in psutil.process_iter(["name"]):
            try:
                if "roblox" in p.info["name"].lower(): return True
            except: pass
    # fallback: dumpsys
    try:
        r = subprocess.run(
            ["dumpsys","activity","activities"],
            capture_output=True, text=True, timeout=5)
        return "com.roblox.client" in r.stdout
    except:
        return False

def kill_roblox():
    info("Killing Roblox...")
    cmds = [
        ["am","force-stop","com.roblox.client"],
        ["killall","com.roblox.client"],
    ]
    done = False
    for cmd in cmds:
        try:
            subprocess.run(cmd, capture_output=True, timeout=5)
            done = True
        except: pass
    if done: ok("Roblox killed")
    else:    warn("Kill ล้มเหลว — ลอง root")

# ── screenshot termux ─────────────────────────────────────────
def capture_screen():
    path = str(CFG_DIR / f"cap_{int(time.time())}.png")
    cmds = [
        ["termux-screenshot", "-f", path],
        ["screencap", "-p", path],
        ["scrcpy", "--screenshot", path],
    ]
    for cmd in cmds:
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=15)
            if r.returncode == 0 and os.path.exists(path):
                ok(f"Screenshot: {path}")
                # ส่ง discord ผ่าน raw multipart
                if cfg["webhook_url"] and HAS_REQUESTS:
                    with open(path,"rb") as f:
                        requests.post(cfg["webhook_url"],
                            files={"file":("screenshot.png",f,"image/png")},
                            data={"content":"📸 STAR! Screen Capture"},
                            timeout=15)
                    ok("ส่ง Discord สำเร็จ")
                return path
        except: pass
    warn("Screenshot ล้มเหลว — ติดตั้ง termux-api: pkg install termux-api")
    return None

# ── account utils ─────────────────────────────────────────────
def list_accounts():
    files = list(ACC_DIR.glob("*.cookie"))
    if not files:
        warn("ไม่มีบัญชี — เพิ่มที่เมนู 16")
        return []
    for i,f in enumerate(files,1):
        active = " ← active" if f.stem == cfg["active_account"] else ""
        print(f"  {G}{i:2}.{X} {f.stem}{Y}{active}{X}")
    return files

def add_account():
    name = ask("ชื่อบัญชี (เช่น main, alt1)")
    if not name: return
    ck   = ask(".ROBLOSECURITY cookie")
    if not ck: return
    uid  = ask("User ID (optional)")
    path = ACC_DIR / f"{name}.cookie"
    path.write_text(ck)
    path.chmod(0o600)
    meta = ACC_DIR / f"{name}.json"
    meta.write_text(json.dumps({"name":name,"uid":uid}))
    ok(f"เพิ่มบัญชี '{name}' แล้ว")

def switch_account():
    files = list_accounts()
    if not files: return
    n = ask("ชื่อบัญชีที่ต้องการสลับ")
    f = ACC_DIR / f"{n}.cookie"
    if not f.exists(): err(f"ไม่พบ: {n}"); return
    # copy to main cookie
    (CFG_DIR/"cookie.txt").write_text(f.read_text())
    cfg["active_account"] = n; save_cfg(cfg)
    ok(f"สลับไปบัญชี '{n}' แล้ว")

def delete_account():
    list_accounts()
    n = ask("ชื่อบัญชีที่ต้องการลบ")
    for ext in [".cookie",".json"]:
        p = ACC_DIR / f"{n}{ext}"
        if p.exists(): p.unlink()
    ok(f"ลบ '{n}' แล้ว")

# ── find by username ──────────────────────────────────────────
def find_by_username():
    u = ask("Roblox Username")
    if not u or not HAS_REQUESTS: return
    try:
        r = requests.post(
            "https://users.roblox.com/v1/usernames/users",
            json={"usernames":[u],"excludeBannedUsers":False},
            timeout=10)
        users = r.json().get("data",[])
        if users:
            d = users[0]
            ok(f"Username  : {d['name']}")
            ok(f"User ID   : {d['id']}")
            ok(f"Display   : {d['displayName']}")
            ok(f"Profile   : https://www.roblox.com/users/{d['id']}/profile")
            discord_send(
                f"👤 **{d['name']}** | ID: `{d['id']}`\n"
                f"Display: {d['displayName']}\n"
                f"https://www.roblox.com/users/{d['id']}/profile",
                title="Find By Username")
        else:
            err(f"ไม่พบ: {u}")
    except Exception as e:
        err(str(e))

# ── low server ────────────────────────────────────────────────
def join_low_server():
    pid = ask("Place ID") or cfg["game_id"]
    if not pid or not HAS_REQUESTS: return
    try:
        r = requests.get(
            f"https://games.roblox.com/v1/games/{pid}/servers/Public?limit=100",
            timeout=10)
        servers = r.json().get("data",[])
        if not servers: err("ไม่พบเซิร์ฟ"); return
        servers.sort(key=lambda s: s.get("playing",9999))
        low = servers[0]
        playing = low.get("playing","?")
        sid = low["id"]
        ok(f"Server: {sid} | players: {playing}")
        url = f"roblox://experiences/start?placeId={pid}&gameInstanceId={sid}"
        launch_roblox(vip_link=url)
    except Exception as e:
        err(str(e))

# ── create vip server ─────────────────────────────────────────
def create_vip_server():
    pid = ask("Place ID") or cfg["game_id"]
    ck  = ask(".ROBLOSECURITY cookie (ว่าง=ใช้จากไฟล์)")
    if not ck:
        cf = CFG_DIR/"cookie.txt"
        ck = cf.read_text().replace(".ROBLOSECURITY=","").strip() if cf.exists() else ""
    if not ck or not HAS_REQUESTS: err("ไม่มี cookie"); return
    try:
        s = requests.Session()
        s.cookies.set(".ROBLOSECURITY", ck, domain=".roblox.com")
        r = s.post("https://auth.roblox.com/v2/logout",timeout=10)
        s.headers["x-csrf-token"] = r.headers.get("x-csrf-token","")
        r2= s.post(f"https://games.roblox.com/v1/games/vip-servers/{pid}",
                   json={"expectedPrice":0},timeout=10)
        d = r2.json()
        if "id" in d:
            code = d.get("joinCode","")
            link = f"https://www.roblox.com/games/{pid}?privateServerLinkCode={code}"
            ok(f"VIP Server: {link}")
            cfg["vip_servers"].append(link); save_cfg(cfg)
            discord_send(f"🎮 VIP Created\n{link}", title="Create VIP")
        else:
            err(f"ล้มเหลว: {d}")
    except Exception as e:
        err(str(e))

# ── fps / graphics ────────────────────────────────────────────
def set_fps(fps):
    cfg["fps_cap"]=fps; save_cfg(cfg)
    # Android: write to Roblox data dir (ต้องการ root)
    paths = [
        Path("/data/data/com.roblox.client/files/ClientSettings"),
        Path("/sdcard/Android/data/com.roblox.client/files/ClientSettings"),
    ]
    payload = json.dumps({"DFIntTaskSchedulerTargetFps": fps})
    written = False
    for p in paths:
        try:
            p.mkdir(parents=True, exist_ok=True)
            (p/"ClientAppSettings.json").write_text(payload)
            ok(f"FPS={fps} → {p}"); written=True; break
        except: pass
    if not written:
        warn("เขียนไฟล์ล้มเหลว — ต้องการ root")
        # save ไว้ใน star dir
        (CFG_DIR/"ClientAppSettings.json").write_text(payload)
        ok(f"บันทึกที่ {CFG_DIR}/ClientAppSettings.json")
        info("copy ไปที่ ClientSettings ด้วย root เอง")

def set_graphics(lvl):
    cfg["graphics_level"]=lvl; save_cfg(cfg)
    paths = [
        Path("/data/data/com.roblox.client/files/ClientSettings"),
        Path("/sdcard/Android/data/com.roblox.client/files/ClientSettings"),
    ]
    payload = json.dumps({
        "DFIntTaskSchedulerTargetFps": cfg["fps_cap"],
        "FIntRomarkStartWithGraphicQualityLevel": lvl
    })
    for p in paths:
        try:
            p.mkdir(parents=True,exist_ok=True)
            (p/"ClientAppSettings.json").write_text(payload)
            ok(f"Graphics={lvl} → {p}"); return
        except: pass
    (CFG_DIR/"ClientAppSettings.json").write_text(payload)
    ok(f"บันทึกที่ {CFG_DIR}/ClientAppSettings.json")

# ── mute roblox (Android) ─────────────────────────────────────
def mute_roblox():
    info("Muting Roblox...")
    cmds = [
        ["media","volume","--stream","3","--set","0"],
        ["service","call","audio","3","i32","3","i32","0","i32","1"],
    ]
    done=False
    for cmd in cmds:
        try:
            subprocess.run(cmd,capture_output=True,timeout=5)
            done=True; break
        except: pass
    ok("Roblox muted (stream 3)") if done else warn("Mute ล้มเหลว")

# ── threads ───────────────────────────────────────────────────
_threads = {}

class RejoinThread(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.running=True; self.count=0; self.start_time=time.time()

    def run(self):
        log("RejoinThread started")
        while self.running:
            self.count += 1
            running = roblox_running()
            if not running:
                warn(f"[{ts()}] Roblox ไม่ทำงาน — rejoin #{self.count}")
                launch_roblox()
                discord_raw(f"🔄 Auto Rejoin #{self.count} | {ts()}")
            # close every N min
            if cfg["close_every_minutes"]>0 and \
               self.count % cfg["close_every_minutes"]==0:
                info(f"[{ts()}] Scheduled restart #{self.count}")
                kill_roblox(); time.sleep(5); launch_roblox()
            time.sleep(cfg["rejoin_interval"])

class CrashWatcher(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.running=True; self._prev=roblox_running()

    def run(self):
        log("CrashWatcher started")
        while self.running:
            time.sleep(15)
            now = roblox_running()
            if self._prev and not now:
                warn(f"[{ts()}] Crash detected!")
                discord_send("💥 Crash detected — relaunching...",
                             title="Crash",color="ff0000")
                time.sleep(5); launch_roblox()
            self._prev = now

class WebhookCapture(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.running=True

    def run(self):
        log("WebhookCapture started")
        while self.running:
            time.sleep(cfg["webhook_capture_interval"])
            st = "✅ running" if roblox_running() else "❌ stopped"
            cap = capture_screen()
            msg = (f"📡 Status | {ts()}\n"
                   f"Roblox: {st}\n"
                   f"Account: {cfg['active_account']}")
            discord_send(msg, title="Webhook Loop Capture")

def start_t(name, cls):
    if name in _threads and _threads[name].is_alive():
        warn(f"{name} ทำงานอยู่แล้ว"); return
    t = cls(); t.start(); _threads[name]=t
    ok(f"{name} เริ่มแล้ว")

def stop_t(name):
    if name in _threads:
        _threads[name].running=False; ok(f"{name} หยุดแล้ว")
    else:
        warn(f"{name} ไม่ได้ทำงาน")

def thread_status():
    if not _threads: return f"{D}ไม่มี thread{X}"
    parts=[]
    for n,t in _threads.items():
        col = G if t.is_alive() else R
        parts.append(f"{col}{n}{X}")
    return " | ".join(parts)

# ── settings ──────────────────────────────────────────────────
def settings_menu():
    while True:
        os.system("clear")
        print(f"\n{Y}  ══ Settings ══{X}")
        fields = [
            ("1",  "Webhook URL",           "webhook_url"),
            ("2",  "Game / Place ID",       "game_id"),
            ("3",  "Rejoin Interval (s)",   "rejoin_interval"),
            ("4",  "Close Every (min,0=off)","close_every_minutes"),
            ("5",  "Webhook Capture (s)",   "webhook_capture_interval"),
            ("6",  "FPS Cap",               "fps_cap"),
            ("7",  "Graphics Level 1-10",   "graphics_level"),
            ("8",  "Multi Instance count",  "multi_instance"),
            ("9",  "Mute Roblox",           "mute_roblox"),
            ("10", "Auto Small Screen",     "auto_small_screen"),
            ("11", "Auto Hide Screen",      "auto_hide_screen"),
            ("12", "Auto Sort Screen",      "auto_sort_screen"),
        ]
        for num,label,key in fields:
            val = cfg.get(key,"")
            print(f"  {C}{num:>2}{X}  {label:<26} {D}{val}{X}")
        print(f"  {C} 0{X}  กลับ\n")
        ch = ask("เลือก")
        if ch=="0": break
        m = {f[0]:f[2] for f in fields}
        if ch in m:
            key = m[ch]
            cur = cfg[key]
            v = ask(f"{key} [{cur}]")
            if v=="": continue
            if isinstance(cur,bool):
                cfg[key] = v.lower() in ("1","true","yes","y")
            elif isinstance(cur,int):
                cfg[key] = int(v)
            else:
                cfg[key] = v
            save_cfg(cfg)
            ok(f"บันทึก {key} = {cfg[key]}")
            if key=="fps_cap":      set_fps(cfg[key])
            if key=="graphics_level": set_graphics(cfg[key])

# ── main menu ─────────────────────────────────────────────────
def header():
    os.system("clear")
    print(f"{Y}  ╔══════════════════════════════════════════════╗")
    print(f"  ║  {R}S{Y}T{G}A{C}R{M}!{Y}  Rejoin Roblox — Termux v1.0     ║")
    print(f"  ║  Built by Olivia — discord.gg/ojailbreaks   ║")
    print(f"  ╚══════════════════════════════════════════════╝{X}")

def main():
    while True:
        header()
        running = roblox_running()
        roblox_st = f"{G}✓ running{X}" if running else f"{R}✗ stopped{X}"
        print(f"\n  {D}roblox: {roblox_st} | account: {cfg['active_account']} | game: {cfg['game_id'] or '?'}{X}")
        print(f"  {D}threads: {thread_status()}{X}\n")

        print(f"  {Y}── ระบบจัดการ Roblox & การเข้าเกม ──────{X}")
        print(f"  {C} 1{X}  เริ่ม Auto Rejoin")
        print(f"  {C} 2{X}  หยุด Auto Rejoin")
        print(f"  {C} 3{X}  Rejoin ตอนนี้เลย")
        print(f"  {C} 4{X}  Custom Join (Place ID เอง)")
        print(f"  {C} 5{X}  Join Low Server")
        print(f"  {C} 6{X}  Join VIP Server")
        print(f"  {C} 7{X}  Join Multiple VIP")
        print(f"  {C} 8{X}  Create VIP Server")
        print(f"  {C} 9{X}  เปิดหลาย Instance ({cfg['multi_instance']}x)")

        print(f"\n  {Y}── จัดการ Roblox ───────────────────────{X}")
        print(f"  {C}10{X}  Kill Roblox")
        print(f"  {C}11{X}  Restart Roblox (Kill+Launch)")
        print(f"  {C}12{X}  Mute Roblox Sound")
        print(f"  {C}13{X}  Set FPS")
        print(f"  {C}14{X}  Set Graphics")

        print(f"\n  {Y}── ภาพ & Discord ───────────────────────{X}")
        print(f"  {C}20{X}  Capture Screen → Discord")
        print(f"  {C}21{X}  Find By Username → Discord")
        print(f"  {C}22{X}  เริ่ม Webhook Loop Capture")
        print(f"  {C}23{X}  หยุด Webhook Loop Capture")
        print(f"  {C}24{X}  ทดสอบ Webhook")

        print(f"\n  {Y}── ระบบจัดการความเสถียร ────────────────{X}")
        print(f"  {C}30{X}  เริ่ม Crash Watcher")
        print(f"  {C}31{X}  หยุด Crash Watcher")

        print(f"\n  {Y}── บัญชี ────────────────────────────────{X}")
        print(f"  {C}40{X}  ดูรายการบัญชี")
        print(f"  {C}41{X}  เพิ่มบัญชี")
        print(f"  {C}42{X}  สลับบัญชี")
        print(f"  {C}43{X}  ลบบัญชี")

        print(f"\n  {C}99{X}  Settings")
        print(f"  {C} 0{X}  ออก\n")

        ch = ask("เลือกฟังก์ชัน")
        print()

        if   ch=="1":  start_t("RejoinThread", RejoinThread)
        elif ch=="2":  stop_t("RejoinThread")
        elif ch=="3":
            kill_roblox(); time.sleep(3); launch_roblox()
        elif ch=="4":
            pid = ask("Place ID"); launch_roblox(place_id=pid)
        elif ch=="5":  join_low_server()
        elif ch=="6":
            if cfg["vip_servers"]:
                for i,v in enumerate(cfg["vip_servers"],1):
                    print(f"  {i}. {v}")
                idx = ask("เลือก (เลข)")
                try:
                    launch_roblox(vip_link=cfg["vip_servers"][int(idx)-1])
                except: err("เลขไม่ถูก")
            else:
                url = ask("VIP Server URL")
                cfg["vip_servers"].append(url); save_cfg(cfg)
                launch_roblox(vip_link=url)
        elif ch=="7":
            for v in cfg["vip_servers"]:
                launch_roblox(vip_link=v); time.sleep(4)
        elif ch=="8":  create_vip_server()
        elif ch=="9":
            pid = cfg["game_id"] or ask("Place ID")
            for _ in range(cfg["multi_instance"]):
                launch_roblox(place_id=pid); time.sleep(4)
        elif ch=="10": kill_roblox()
        elif ch=="11": kill_roblox(); time.sleep(5); launch_roblox()
        elif ch=="12": mute_roblox()
        elif ch=="13":
            fps = ask("FPS (เช่น 60)")
            if fps.isdigit(): set_fps(int(fps))
        elif ch=="14":
            lvl = ask("Level 1-10")
            if lvl.isdigit(): set_graphics(int(lvl))
        elif ch=="20": capture_screen()
        elif ch=="21": find_by_username()
        elif ch=="22": start_t("WebhookCapture", WebhookCapture)
        elif ch=="23": stop_t("WebhookCapture")
        elif ch=="24":
            discord_send("✅ Webhook test OK", title="Test"); ok("ส่งแล้ว")
        elif ch=="30": start_t("CrashWatcher", CrashWatcher)
        elif ch=="31": stop_t("CrashWatcher")
        elif ch=="40": list_accounts()
        elif ch=="41": add_account()
        elif ch=="42": switch_account()
        elif ch=="43": delete_account()
        elif ch=="99": settings_menu()
        elif ch=="0":
            ok("STAR! Rejoin Termux — bye.")
            for t in _threads.values(): t.running=False
            sys.exit(0)
        else:
            warn(f"ไม่พบ: {ch}")

        input(f"\n{D}  Enter เพื่อกลับ...{X}")

if __name__ == "__main__":
    main()
