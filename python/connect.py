"""CommunicationMod child. Observe the user's game without starting or loading runs."""

import os, sys, queue, time, traceback, json, socket, codecs
from pathlib import Path

base = Path(__file__).resolve().parent
root = base / "upstream"
paths = [str(root / "python"), str(base / "vendor")]
os.environ.update(
    OPENBLAS_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    PYTHONPATH=os.pathsep.join(paths),
    PYTHONNOUSERSITE="1",
    PYTHONUTF8="1",
)
os.environ.pop("PYTHONHOME", None)
os.chdir(root)
sys.path[:0] = paths
from sts_bridge import agent, seeds, rngfix, recover


def identity(msg):
    g = (msg or {}).get("game_state") or {}
    m = g.get("selfsts") or {}
    if (
        msg
        and msg.get("in_game")
        and g.get("ingame_standard")
        and type(m.get("autoplay")) is bool
        and g.get("class") in ("IRONCLAD", "THE_SILENT")
        and m.get("version") == 31
        and type(g.get("seed")) is int
        and type(g.get("ascension_level")) is int
        and 0 <= g["ascension_level"] <= 20
        and "rng" in g
    ):
        return g["class"], g["seed"], g["ascension_level"]


class Switch(Exception):
    pass


class Manual(Exception):
    pass


def screen(msg):
    g = (msg or {}).get("game_state") or {}
    return (
        identity(msg),
        g.get("floor"),
        g.get("screen_type"),
        g.get("room_phase"),
        (g.get("selfsts") or {}).get("autoplay"),
        g.get("choice_list"),
    )


def prompt(port, msg):
    lang = (msg.get("game_state") or {}).get("ingame_language")
    label = (
        "请手动选择，或按 P 托管"
        if lang in ("ZHS", "ZHT")
        else "Choose manually or press P for autoplay"
    )
    payload = {"adv": dict(seq=-1, auto=False, marks=[], lines=[[[label, "dim"]]])}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.sendto(json.dumps(payload).encode(), ("127.0.0.1", port))


class Session(agent.Link):
    pending = current = active = None

    def recv(self):
        if self.pending is not None:
            msg, self.pending = self.pending, None
            return msg
        while True:
            try:
                return self._take(self.inbox.get(timeout=2))
            except queue.Empty:
                self.send("state")

    def _take(self, item):
        msg = super()._take(item)
        if msg is None or "in_game" in msg:
            self.current = msg
            if self.active and identity(msg) != self.active:
                raise Switch
        return msg

    def send(self, command):
        verb = command.lower().split()[0]
        if verb in ("start", "exit", "quit"):
            raise Switch
        if verb not in ("wait", "state"):
            if not self.active or self.active != identity(self.current):
                raise Switch
            if (
                not self.autoplay
                or not self.current["game_state"]["selfsts"]["autoplay"]
            ):
                raise Manual
        super().send(command)


class Requests(recover.Requests):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seq = time.time_ns() // 1000000


def job_for(msg, port, out):
    cls, seed, asc = identity(msg)
    mod = msg["game_state"]["selfsts"]
    silent = cls == "THE_SILENT"
    model = "silent_sbc3" if silent else "rd9"
    job = dict(
        mode="shadow",
        attach=True,
        policy="net",
        policy_seed=0,
        seed=seeds.get_string(seed) or "0",
        seed_long=seed,
        ascension=asc,
        character="silent" if silent else "ironclad",
        model=str(root / "models" / model),
        w_model=str(root / "models" / ("w_" + model)),
        w_port=port,
        canon_port=port,
        advisor=True,
        advisor_port=port,
        advisor_style=str(base.parent / "Apotheosis-InGame.logs/advisor_style.json"),
        stop="none",
        predict=False,
        delay=0.5,
        macro_delay=0.5,
        final_act=bool(mod.get("final_act")),
        recover="always",
        refusal_resync=True,
        search="off",
        fps=120,
        pause=0,
        actions=[],
        out=str(out),
    )
    if silent:
        job["caps"] = dict(invincible_turn_plays=15, turn_card_plays=70)
    else:
        job["v_model"] = str(root / "models/v_rd9")
    return job


def main():
    if sys.argv[1:] == ["--check"]:
        import sts_env._native
        from sts_bridge.net import Net

        for model in ("rd9", "w_rd9", "v_rd9", "silent_sbc3", "w_silent_sbc3"):
            Net.load(str(root / "models" / model))
        (base / "fields.json").write_text(
            sts_env._native.canonical_fields_json()[0], encoding="utf8"
        )
        print("Loaded both policies and all three value networks.")
        return
    # Java 8 writes CommunicationMod's stream in the system charset.
    try:
        charset = codecs.lookup(sys.argv[2]).name
    except LookupError:
        charset = "utf-8"
    sys.stdin.reconfigure(encoding=charset, errors="replace")
    port = int(sys.argv[1])
    if not 0 < port < 65536:
        raise ValueError("invalid overlay port")
    rngfix.ask(os.environ, False)
    rngfix.apply()
    recover.Requests = Requests
    folder = (
        base.parent
        / "Apotheosis-InGame.logs"
        / f"{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}"
    )
    folder.mkdir(parents=True)
    link = Session(folder)
    link.log(f"Menu mode, port {port}")
    print("ready", flush=True)
    previous = None
    held = None
    attempts = 0
    while True:
        msg = link.recv()
        if msg is None:
            break
        who = identity(msg)
        if held is not None and held == screen(msg):
            prompt(port, msg)
            time.sleep(0.35)
            link.send("state")
            continue
        held = None
        if who != previous:
            previous, attempts = who, 0
            link.log(f"Run: {who}")
        if who and attempts < 3:
            attempts += 1
            out = folder / str(time.time_ns())
            out.mkdir()
            link.pending, link.active = msg, who
            try:
                result = agent.run_shadow(job_for(msg, port, out), link)
                link.log(str(result)[:500])
                if result.get("ok"):
                    attempts = 3
            except Manual:
                link.log("Waiting for a manual choice or P")
                held = screen(link.current)
                attempts = 0
                prompt(port, link.current)
            except Switch:
                link.log("Handed control back to the game")
                if identity(link.current) != who:
                    previous = None
            except Exception:
                link.log(traceback.format_exc())
            finally:
                link.pending = link.active = link.kept = None
                link.messages.flush()
            if link.current is None:
                break
        time.sleep(0.5)
        link.send("state")


if __name__ == "__main__":
    try:
        main()
    except (BrokenPipeError, EOFError):
        pass
