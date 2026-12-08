import json
import time
import psutil
import tkinter as tk
import threading
import winsound

BROWSERS = [
    "chrome.exe",
    "msedge.exe",
    "firefox.exe",
    "brave.exe",
    "opera.exe"
]

GAMES = [
    "steam.exe",
    "epicgameslauncher.exe",
    "riotclientservices.exe",
    "valorant.exe",
    "robloxplayerbeta.exe",
    "minecraft.exe",
    "discord.exe"
]


def close_programs(programs):
    """Close running programs by process name."""
    for process in psutil.process_iter(["name"]):
        try:
            name = process.info["name"]

            if name and name.lower() in programs:
                process.kill()

        except (psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess):
            pass


def show_study_mode_popup():
    """Show centered popup."""

    root = tk.Tk()

    root.overrideredirect(True)
    root.configure(bg="black")
    root.attributes("-topmost", True)

    width = 520
    height = 150

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    x = (screen_width - width) // 2
    y = (screen_height - height) // 2

    root.geometry(f"{width}x{height}+{x}+{y}")

    label = tk.Label(
        root,
        text="Study Mode Activated",
        font=("Segoe UI", 26, "bold"),
        bg="black",
        fg="white"
    )

    label.pack(expand=True, fill="both")

    root.after(2500, root.destroy)

    root.mainloop()


last_status = None

print("StudyShield Blocker Started")

while True:

    try:

        with open("status.json", "r", encoding="utf-8") as file:
            data = json.load(file)

        status = data.get("status", "allow")

        if status != last_status:

            if status == "block":

                print("Study Mode ON")

                # Close browsers
                close_programs(BROWSERS)

                # Close games
                close_programs(GAMES)

                # Play alert sound
                winsound.Beep(450, 800)

                winsound.PlaySound(
                    "alert.wav",
                    winsound.SND_FILENAME | winsound.SND_ASYNC
                )
                # Show popup without blocking the loop
                threading.Thread(
                    target=show_study_mode_popup,
                    daemon=True
                ).start()
                

            else:

                print("Study Mode OFF")

            last_status = status

    except FileNotFoundError:
        print("status.json not found")

    except json.JSONDecodeError:
        print("Invalid status.json")

    except Exception as e:
        print(e)

    time.sleep(1)