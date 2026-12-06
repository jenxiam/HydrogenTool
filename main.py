import time
import tkinter as tk
import calculation as calc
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

unit_button_frame = tk.Frame(root)
unit_button_frame.pack(fill="x", padx=8, pady=(0, 8))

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

demand_countdowns = []
countdown_started_at = time.monotonic()
selected_unit = "Unit1"
main_unit_fields = {
    "pointspersecond",
    "demandu1",
    "demandu2",
    "nextdemandu1",
    "nextdemandu2",
}


def format_value(value):
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def format_countdown(seconds):
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"


def display_field(name, value, indentation=""):
    prefix = f"{indentation}{name}: "
    line_number = int(text.index("end-1c").split(".")[0])
    if (
        name.casefold() == "demand time left"
        and isinstance(value, (int, float))
        and not isinstance(value, bool)
    ):
        displayed_value = format_countdown(
            calc.calculate_time_remaining(value, 0)
        )
        demand_countdowns.append((line_number, len(prefix), value))
    else:
        displayed_value = format_value(value)
    text.insert(tk.END, f"{prefix}{displayed_value}\n")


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
        display_field(name, server[name])

    state = server.get("state") or {}
    for group_name in sorted(state, key=str.casefold):
        if group_name.casefold() in ("unit1", "unit2"):
            continue
        text.insert(tk.END, f"\n{group_name}\n")
        group = state[group_name] or {}
        for name in sorted(group, key=str.casefold):
            display_field(name, group[name], "  ")

    for unit_name in ("Unit1", "Unit2"):
        group = state.get(unit_name) or {}
        for name in sorted(group, key=str.casefold):
            if name.casefold() in main_unit_fields:
                display_field(f"{unit_name} {name}", group[name])

        unit_number = unit_name[-1]
        next_demand = group.get(f"NextDemandU{unit_number}")
        next_aprm = (
            calc.calculate_power(next_demand)
            if isinstance(next_demand, (int, float))
            and not isinstance(next_demand, bool)
            else None
        )
        display_field(
            f"NextAprmU{unit_number}",
            f"{next_aprm:.3f}" if next_aprm is not None else None,
        )

    text.insert(tk.END, f"\n{selected_unit.replace('Unit', 'Unit ')}\n")
    selected_group = state.get(selected_unit) or {}
    for name in sorted(selected_group, key=str.casefold):
        if name.casefold() not in main_unit_fields:
            display_field(name, selected_group[name], "  ")


def update_display():
    demand_countdowns.clear()
    text.delete("1.0", tk.END)
    requested_job_id = job_id_entry.get().strip().casefold()

    if not requested_job_id:
        text.insert(tk.END, "Enter a jobId to view that server's details.")
    else:
        response = df.load_serveroutputfile()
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


def select_unit(unit_name):
    global selected_unit
    selected_unit = unit_name
    update_display()


def refresh_serveroutputfile():
    global countdown_started_at
    response = df.update_serveroutputfile()
    if response.get("error"):
        refresh_error = response["error"]
    else:
        countdown_started_at = time.monotonic()
        refresh_error = None

    update_display()
    if refresh_error:
        text.insert(
            tk.END,
            f"\nServer refresh failed; showing cached data. Error: {refresh_error}",
        )
    root.after(60000, refresh_serveroutputfile)


def update_countdowns():
    elapsed_seconds = time.monotonic() - countdown_started_at
    for line_number, prefix_length, demand_time in demand_countdowns:
        value_start = f"{line_number}.0+{prefix_length}c"
        text.delete(value_start, f"{line_number}.end")
        remaining = calc.calculate_time_remaining(demand_time, elapsed_seconds)
        text.insert(value_start, format_countdown(remaining))
    root.after(1000, update_countdowns)


tk.Button(
    unit_button_frame,
    text="Unit 1",
    command=lambda: select_unit("Unit1"),
).pack(side="left", padx=(0, 8))
tk.Button(
    unit_button_frame,
    text="Unit 2",
    command=lambda: select_unit("Unit2"),
).pack(side="left")

search_button.config(command=update_display)
job_id_entry.bind(
    "<Return>",
    lambda event: update_display(),
)

refresh_serveroutputfile()
update_countdowns()
root.mainloop()
