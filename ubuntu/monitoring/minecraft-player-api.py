#!/usr/bin/env python3
import glob
import json
import re
import shutil
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

players = set()
lock = threading.Lock()


def process(line):
    if "Server started." in line:
        with lock:
            players.clear()
        return

    connected = re.search(r"Player connected: (.*?), xuid:", line)
    disconnected = re.search(r"Player disconnected: (.*?), xuid:", line)

    with lock:
        if connected:
            players.add(connected.group(1))
        elif disconnected:
            players.discard(disconnected.group(1))


def follow_logs():
    try:
        result = subprocess.run(
            ["journalctl", "-u", "minecraft-bedrock", "--no-pager",
             "-o", "cat"],
            capture_output=True, text=True, check=True
        )
        lines = result.stdout.splitlines()
        starts = [i for i, line in enumerate(lines)
                  if "Server started." in line]

        if starts:
            for line in lines[starts[-1] + 1:]:
                process(line)

        proc = subprocess.Popen(
            ["journalctl", "-u", "minecraft-bedrock", "-f",
             "-n", "0", "-o", "cat"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, bufsize=1
        )
        for line in proc.stdout:
            process(line)
    except Exception as exc:
        print(f"Log-Überwachung fehlgeschlagen: {exc}", flush=True)


def cpu_snapshot():
    with open("/proc/stat", "r") as f:
        values = [int(v) for v in f.readline().split()[1:]]
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    return sum(values), idle


def cpu_usage():
    total1, idle1 = cpu_snapshot()
    time.sleep(0.5)
    total2, idle2 = cpu_snapshot()
    total_delta = total2 - total1
    idle_delta = idle2 - idle1

    if total_delta <= 0:
        return 0.0

    return round(max(0.0, min(
        100.0, 100.0 * (total_delta - idle_delta) / total_delta
    )), 1)



def battery_metrics():
    data = {
        "battery_state": None,
        "battery_energy_wh": None,
        "battery_energy_full_wh": None,
        "battery_discharge_w": None,
        "battery_runtime_seconds": None,
        "battery_shutdown_seconds": None,
        "battery_shutdown_threshold": 30
    }

    try:
        devices = subprocess.check_output(
            ["upower", "-e"], text=True, timeout=3
        ).splitlines()

        device = next(d for d in devices if "battery_BAT0" in d)

        output = subprocess.check_output(
            ["upower", "-i", device],
            text=True, timeout=3
        )

        fields = {}
        for line in output.splitlines():
            if ":" in line:
                key, value = line.strip().split(":", 1)
                fields[key] = value.strip()

        def number(key):
            value = fields.get(key, "")
            match = re.search(r"[0-9]+(?:[.,][0-9]+)?", value)
            return float(match.group().replace(",", ".")) if match else None

        state = fields.get("state")
        energy = number("energy")
        full = number("energy-full")
        rate = number("energy-rate")
        empty = number("energy-empty") or 0
        percent = number("percentage")

        data["battery_state"] = state
        data["battery_energy_wh"] = energy
        data["battery_energy_full_wh"] = full
        data["battery_discharge_w"] = rate if state == "discharging" else 0

        if state == "discharging":
            if percent is not None and percent <= 30:
                data["battery_shutdown_seconds"] = 0

            if energy is not None and full is not None and rate and rate > 0:
                reserve = empty + (full - empty) * 0.30

                data["battery_runtime_seconds"] = max(
                    0, round((energy - empty) / rate * 3600)
                )

                data["battery_shutdown_seconds"] = (
                    0 if percent is not None and percent <= 30
                    else max(0, round((energy - reserve) / rate * 3600))
                )

    except Exception as exc:
        print(f"Akku-Messung fehlgeschlagen: {exc}", flush=True)

    return data


def system_metrics():
    cpu_percent = cpu_usage()

    # CPU-Pakettemperatur
    cpu_temp_c = None
    for zone in glob.glob("/sys/class/thermal/thermal_zone*"):
        try:
            with open(zone + "/type", "r") as f:
                sensor_type = f.read().strip()
            if sensor_type == "x86_pkg_temp":
                with open(zone + "/temp", "r") as f:
                    raw_temp = int(f.read().strip())
                if raw_temp > 0:
                    cpu_temp_c = round(raw_temp / 1000.0, 1)
                    break
        except (OSError, ValueError):
            pass

    # RAM
    meminfo = {}
    with open("/proc/meminfo", "r") as f:
        for line in f:
            key, value = line.split(":", 1)
            meminfo[key] = int(value.strip().split()[0])

    ram_total_kib = meminfo["MemTotal"]
    ram_available_kib = meminfo.get("MemAvailable", meminfo["MemFree"])
    ram_used_kib = max(0, ram_total_kib - ram_available_kib)
    ram_percent = round(100.0 * ram_used_kib / ram_total_kib, 1)

    # Festplatte des Root-Dateisystems
    disk = shutil.disk_usage("/")
    disk_percent = round(100.0 * disk.used / disk.total, 1)

    # Akku
    battery_percent = None
    try:
        with open("/sys/class/power_supply/BAT0/capacity", "r") as f:
            battery_percent = int(f.read().strip())
    except (OSError, ValueError):
        pass

    # Netzteil
    power_connected = None
    try:
        with open("/sys/class/power_supply/AC/online", "r") as f:
            power_connected = f.read().strip() == "1"
    except OSError:
        pass

    # Uptime des gesamten Ubuntu-Systems
    with open("/proc/uptime", "r") as f:
        uptime_seconds = int(float(f.read().split()[0]))

    gib = 1024 ** 3

    return {
        "cpu_percent": cpu_percent,
        "cpu_temp_c": cpu_temp_c,
        "ram_percent": ram_percent,
        "ram_used_gib": round(ram_used_kib / 1024 / 1024, 2),
        "ram_total_gib": round(ram_total_kib / 1024 / 1024, 2),
        "disk_percent": disk_percent,
        "disk_free_gib": round(disk.free / gib, 2),
        "disk_total_gib": round(disk.total / gib, 2),
        "battery_percent": battery_percent,
        "power_connected": power_connected,
        "uptime_seconds": uptime_seconds,
        **battery_metrics()
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/players":
            with lock:
                names = sorted(players)
            data = {"count": len(names), "players": names}

        elif self.path == "/status":
            active = subprocess.run(
                ["systemctl", "is-active", "--quiet", "minecraft-bedrock"],
                check=False
            ).returncode == 0
            data = {
                "status": "online" if active else "offline",
                "active": active
            }

        elif self.path == "/system":
            try:
                data = system_metrics()
            except Exception as exc:
                self.send_error(500, f"Systemmessung fehlgeschlagen: {exc}")
                return

        elif self.path == "/dyndns":
            try:
                with open("/var/lib/minecraft-dyndns/status.json", "r") as f:
                    data = json.load(f)
            except FileNotFoundError:
                data = {
                    "status": "unknown",
                    "message": "Noch keine DynDNS-Prüfung vorhanden",
                    "checked_at": None,
                    "last_update_at": None,
                    "public_ip": None,
                    "dns_ip": None
                }
            except Exception as exc:
                self.send_error(500, f"DynDNS-Status konnte nicht gelesen werden: {exc}")
                return

        else:
            self.send_error(404)
            return

        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


threading.Thread(target=follow_logs, daemon=True).start()
ThreadingHTTPServer(("192.168.40.10", 8765), Handler).serve_forever()
