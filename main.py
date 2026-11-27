import requests
import tkinter as tk

URL = "https://hydrogen.realisticbwr.org/api/public/servers"

root = tk.Tk()
root.title("Hydrogen Tool")
root.geometry("800x600")

text = tk.Text(root, wrap=tk.WORD)
text.pack(expand=True, fill="both")

def update_display():
    text.delete("1.0", tk.END)
    try:
        data = requests.get(URL, timeout=10).json()
        for server in data["data"]["servers"]:
            state = server["state"] or {}
            pps = state.get("Misc", {}).get("Total points/second")
            pps_text = f"{pps:.2f}" if pps is not None else "N/A"
            text.insert(tk.END, f"{server['jobId']}\n{pps_text}\n\n")
    except Exception as e:
        text.insert(tk.END, f"Error: {e}")

    root.after(20000, update_display)  # run again in 20 seconds

update_display()
root.mainloop()