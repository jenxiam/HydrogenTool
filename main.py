import tkinter as tk

import datafetch as df

root = tk.Tk()
root.title("Hydrogen Tool")
root.geometry("800x600")

search_frame = tk.Frame(root)
search_frame.pack(fill="x", padx=8, pady=8)

tk.Label(search_frame, text="Job ID:").pack(side="left")
job_id_entry = tk.Entry(search_frame, width=48)
job_id_entry.pack(side="left", padx=8, expand=True, fill="x")
search_button = tk.Button(search_frame, text="Search")
search_button.pack(side="left")

output_frame = tk.Frame(root)
output_frame.pack(expand=True, fill="both", padx=8, pady=(0, 8))

scrollbar = tk.Scrollbar(output_frame)
scrollbar.pack(side="right", fill="y")

text = tk.Text(
    output_frame,
    wrap=tk.WORD,
    yscrollcommand=scrollbar.set,
)
text.pack(side="left", expand=True, fill="both")
scrollbar.config(command=text.yview)


def format_value(value):
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def display_server(server):
    job_id = str(server.get("jobId") or "Unknown")
    job_id_parts = job_id.split("-")
    short_job_id = (
        "-".join(job_id_parts[1:3])
        if len(job_id_parts) == 5
        else job_id
    )
    text.insert(tk.END, f"Job ID: {short_job_id}\n")

    for name in sorted(
        (name for name in server if name not in ("jobId", "state")),
        key=str.casefold,
    ):
        text.insert(tk.END, f"{name}: {format_value(server[name])}\n")

    state = server.get("state") or {}
    for group_name in sorted(state, key=str.casefold):
        text.insert(tk.END, f"\n{group_name}\n")
        group = state[group_name] or {}
        for name in sorted(group, key=str.casefold):
            text.insert(tk.END, f"  {name}: {format_value(group[name])}\n")


def update_display(schedule_refresh=True):
    text.delete("1.0", tk.END)
    requested_job_id = job_id_entry.get().strip().casefold()

    if not requested_job_id:
        text.insert(tk.END, "Enter a jobId to view that server's details.")
    else:
        response = df.fetch_data()
        if response.get("error"):
            text.insert(tk.END, f"Error: {response['error']}")
        else:
            data = response.get("data") or {}
            servers = data.get("servers") or []
            exact_matches = [
                server
                for server in servers
                if str(server.get("jobId") or "").casefold() == requested_job_id
            ]
            matches = exact_matches or [
                server
                for server in servers
                if requested_job_id in str(server.get("jobId") or "").casefold()
            ]

            if not matches:
                text.insert(tk.END, "No server found for that jobId.")
            elif len(matches) > 1:
                text.insert(
                    tk.END,
                    "Multiple servers match. Enter a longer jobId.",
                )
            else:
                display_server(matches[0])

    if schedule_refresh:
        root.after(20000, update_display)


search_button.config(command=lambda: update_display(schedule_refresh=False))
job_id_entry.bind(
    "<Return>",
    lambda event: update_display(schedule_refresh=False),
)

update_display()
root.mainloop()
