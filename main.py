import time
import tkinter as tk
from tkinter import ttk
import webbrowser
import calculation as calc
import datafetch as df

# Window configuration
root = tk.Tk()
root.title("Hydrogen Tool")
root.geometry("800x600")
root.configure(bg="#123d2a")
root.attributes("-alpha", 0.95)

window_bg = "#123d2a"
control_bg = "#1b5e3a"
text_fg = "#ffffff"

style = ttk.Style(root)
style.theme_use("clam")
style.configure(
    "TNotebook",
    background=window_bg,
    borderwidth=0,
)
style.configure(
    "TNotebook.Tab",
    background=control_bg,
    foreground=text_fg,
    padding=(16, 8),
)
style.map(
    "TNotebook.Tab",
    background=[("selected", "#26764a")],
    foreground=[("selected", text_fg)],
)
style.configure(
    "Treeview",
    background=window_bg,
    fieldbackground=window_bg,
    foreground=text_fg,
    rowheight=30,
)
style.configure(
    "Treeview.Heading",
    background=control_bg,
    foreground=text_fg,
)
style.map(
    "Treeview",
    background=[("selected", "#26764a")],
    foreground=[("selected", text_fg)],
)

notebook = ttk.Notebook(root)
notebook.pack(expand=True, fill="both", padx=8, pady=8)
details_tab = tk.Frame(notebook, bg=window_bg)
servers_tab = tk.Frame(notebook, bg=window_bg)
account_tab = tk.Frame(notebook, bg=window_bg)
notebook.add(details_tab, text="Details")
notebook.add(servers_tab, text="Servers")
notebook.add(account_tab, text="Roblox Account")

search_frame = tk.Frame(details_tab, bg=window_bg)
search_frame.pack(fill="x", padx=8, pady=8)

tk.Label(search_frame, text="Job ID:", bg=window_bg, fg=text_fg).pack(side="left")
job_id_entry = tk.Entry(
    search_frame,
    width=48,
    bg=control_bg,
    fg=text_fg,
    insertbackground=text_fg,
)
job_id_entry.pack(side="left", padx=8, expand=True, fill="x")
search_button = tk.Button(
    search_frame,
    text="Search",
    bg=control_bg,
    fg=text_fg,
    activebackground="#26764a",
    activeforeground=text_fg,
)
search_button.pack(side="left")

unit_notebook = ttk.Notebook(details_tab)
unit_notebook.pack(expand=True, fill="both", padx=8, pady=(0, 8))
overview_tab = tk.Frame(unit_notebook, bg=window_bg)
unit1_tab = tk.Frame(unit_notebook, bg=window_bg)
unit2_tab = tk.Frame(unit_notebook, bg=window_bg)
unit_notebook.add(overview_tab, text="Overview")
unit_notebook.add(unit1_tab, text="Unit 1")
unit_notebook.add(unit2_tab, text="Unit 2")


def create_stats_text(parent):
    output_frame = tk.Frame(parent, bg=window_bg)
    output_frame.pack(expand=True, fill="both")
    scrollbar = tk.Scrollbar(
        output_frame,
        bg=control_bg,
        activebackground="#26764a",
        troughcolor=window_bg,
    )
    scrollbar.pack(side="right", fill="y")
    output = tk.Text(
        output_frame,
        wrap=tk.WORD,
        yscrollcommand=scrollbar.set,
        bg=window_bg,
        fg=text_fg,
        insertbackground=text_fg,
        font=("Consolas", 10),
        padx=10,
        pady=10,
    )
    output.tag_configure(
        "title",
        font=("Segoe UI", 13, "bold"),
        foreground="#8df0b2",
    )
    output.tag_configure(
        "section",
        font=("Segoe UI", 10, "bold"),
        foreground="#75e3a5",
    )
    output.tag_configure(
        "emphasis",
        font=("Consolas", 10, "bold"),
    )
    output.pack(side="left", expand=True, fill="both")
    scrollbar.config(command=output.yview)
    return output


overview_text = create_stats_text(overview_tab)
unit_texts = {
    "Unit1": create_stats_text(unit1_tab),
    "Unit2": create_stats_text(unit2_tab),
}
stats_texts = (overview_text, *unit_texts.values())

servers_header = tk.Frame(servers_tab, bg=window_bg)
servers_header.pack(fill="x", padx=12, pady=(12, 8))
tk.Label(
    servers_header,
    text="Available servers",
    bg=window_bg,
    fg=text_fg,
    font=("Segoe UI", 14, "bold"),
).pack(side="left")
server_count_label = tk.Label(
    servers_header,
    text="0 servers",
    bg=window_bg,
    fg=text_fg,
)
server_count_label.pack(side="right")

server_list_frame = tk.Frame(servers_tab, bg=window_bg)
server_list_frame.pack(expand=True, fill="both", padx=12)
server_list_scrollbar = ttk.Scrollbar(server_list_frame, orient="vertical")
server_list_scrollbar.pack(side="right", fill="y")
server_list = ttk.Treeview(
    server_list_frame,
    columns=("number", "job_id"),
    show="headings",
    selectmode="browse",
    yscrollcommand=server_list_scrollbar.set,
)
server_list.heading("number", text="#")
server_list.heading("job_id", text="Job ID")
server_list.column("number", width=60, minwidth=60, stretch=False, anchor="center")
server_list.column("job_id", width=500, minwidth=250, anchor="w")
server_list.tag_configure("even", background="#174a32")
server_list.tag_configure("odd", background=window_bg)
server_list.pack(side="left", expand=True, fill="both")
server_list_scrollbar.config(command=server_list.yview)

tk.Label(
    servers_tab,
    text="Double-click a server, or select it and choose View selected.",
    bg=window_bg,
    fg=text_fg,
).pack(anchor="w", padx=12, pady=(8, 4))

active_countdowns = []
server_data_received_at = time.monotonic()
main_unit_fields = {
    "pointspersecond",
    "demandu1",
    "demandu2",
    "nextdemandu1",
    "nextdemandu2",
}
unit2_misc_fields = {"edg diesel storage", "u2 fss force repair"}
countdown_fields = {"demand time left", "evacuation cooldown"}
demand_time_initial_offset_seconds = 15

# Functions for displaying server information
def format_value(value):
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)

# Countdown formatting and display functions
def format_countdown(seconds):
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"

# Function for displaying field values
def display_field(output, name, value, indentation="", bold=False):
    prefix = f"{indentation}{name:<32}: "
    line_number = int(output.index("end-1c").split(".")[0])
    folded_name = name.casefold()
    if (
        folded_name in ("demand", "nextdemand")
        and isinstance(value, (int, float))
        and not isinstance(value, bool)
    ):
        if value == 0:
            value = "Offsite/Maintenance"
        elif value < 0:
            value = "Unscheduled offsite"
    is_demand_countdown = (
        folded_name == "demand time left"
        or folded_name.endswith(" demand time left")
    )
    initial_offset_seconds = (
        demand_time_initial_offset_seconds if is_demand_countdown else 0
    )
    if (
        any(
            folded_name == timer_name
            or folded_name.endswith(f" {timer_name}")
            for timer_name in countdown_fields
        )
        and isinstance(value, (int, float))
        and not isinstance(value, bool)
    ):
        displayed_value = format_countdown(
            calc.calculate_time_remaining(value, initial_offset_seconds)
        )
        active_countdowns.append(
            (
                output,
                line_number,
                len(prefix),
                value,
                server_data_received_at,
                initial_offset_seconds,
            )
        )
    else:
        displayed_value = format_value(value)
    tags = ("emphasis",) if bold else ()
    output.insert(tk.END, f"{prefix}{displayed_value}\n", *tags)


def find_field(group, names):
    field_names = {name.casefold() for name in names}
    return next(
        (
            (name, value)
            for name, value in group.items()
            if name.casefold() in field_names
        ),
        None,
    )


def display_flags(output, fields):
    if not fields:
        return
    output.insert(tk.END, "\nStatus flags\n", "section")
    for name, value, indentation in sorted(
        fields,
        key=lambda item: item[0].casefold(),
    ):
        display_field(output, name, value, indentation)


def display_fields(output, fields, indentation="", deferred_flags=None):
    ordinary_fields = sorted(
        ((name, value) for name, value in fields if not isinstance(value, bool)),
        key=lambda item: item[0].casefold(),
    )
    boolean_fields = sorted(
        ((name, value) for name, value in fields if isinstance(value, bool)),
        key=lambda item: item[0].casefold(),
    )
    for name, value in ordinary_fields:
        display_field(output, name, value, indentation)
    if boolean_fields:
        if deferred_flags is None:
            display_flags(
                output,
                [(name, value, indentation) for name, value in boolean_fields],
            )
        else:
            deferred_flags.extend(
                (name, value, indentation) for name, value in boolean_fields
            )


def display_overview(server):
    output = overview_text
    status_flags = []
    job_id = str(server.get("jobId") or "Unknown")
    job_id_parts = job_id.split("-")
    short_job_id = (
        "-".join(job_id_parts[1:3])
        if len(job_id_parts) == 5
        else job_id
    )
    output.insert(tk.END, f"Job ID: {short_job_id}\n", "title")

    output.insert(tk.END, "\nServer information\n", "section")
    server_fields = [
        (name, value)
        for name, value in server.items()
        if name.casefold() not in ("jobid", "state", "isprivate")
    ]
    display_fields(output, server_fields, deferred_flags=status_flags)
    is_private = next(
        (
            (name, value)
            for name, value in server.items()
            if name.casefold() == "isprivate"
        ),
        None,
    )
    if is_private:
        display_field(output, *is_private)

    state = server.get("state") or {}
    for group_name in sorted(state, key=str.casefold):
        if group_name.casefold() in ("unit1", "unit2"):
            continue
        group = state[group_name] or {}
        group_fields = [
            (name, value)
            for name, value in group.items()
            if not (
                group_name.casefold() == "misc"
                and (
                    name.casefold() in unit2_misc_fields
                    or name.casefold() == "evacuation cooldown"
                )
            )
        ]
        if group_name.casefold() == "misc":
            demand_time = find_field(
                state.get("Unit1") or {},
                ("Demand Time Left",),
            ) or find_field(
                state.get("Unit2") or {},
                ("Demand Time Left",),
            )
            if demand_time:
                group_fields.append(("Demand Time Left", demand_time[1]))

            unit2 = state.get("Unit2") or {}
            for source_name, display_name in (
                ("GeneratorTemperature", "Generator Temperature"),
                ("TurbineHealth", "TurbineHealth"),
            ):
                field = find_field(unit2, (source_name,))
                if field:
                    group_fields.append((display_name, field[1]))
        if not group_fields:
            continue
        output.insert(tk.END, f"\n{group_name}\n", "section")
        display_fields(output, group_fields, "  ", status_flags)

    misc = state.get("Misc") or {}
    evacuation_cooldown = find_field(misc, ("Evacuation Cooldown",))
    if evacuation_cooldown:
        output.insert(tk.END, "\nTimers\n", "section")
        display_field(output, "Evacuation Cooldown", evacuation_cooldown[1], "  ")

    for unit_name in ("Unit1", "Unit2"):
        output.insert(
            tk.END,
            f"\n{unit_name.replace('Unit', 'Unit ')} overview\n",
            "section",
        )
        group = state.get(unit_name) or {}
        unit_number = unit_name[-1]
        ordered_fields = []
        for label, source_names in (
            ("RTP", ("RTP",)),
            ("APRM", ("APRM",)),
            ("Demand", (f"DemandU{unit_number}", "Demand")),
        ):
            field = find_field(group, source_names)
            if field:
                ordered_fields.append((label, field[1], False))

        current_demand = find_field(
            group,
            (f"DemandU{unit_number}", "Demand"),
        )
        recommended_aprm = (
            calc.calculate_power(current_demand[1])
            if current_demand
            and isinstance(current_demand[1], (int, float))
            and not isinstance(current_demand[1], bool)
            and current_demand[1] > 0
            else None
        )
        ordered_fields.append(
            (
                "RecommendedAprm",
                f"{recommended_aprm:.3f}" if recommended_aprm is not None else None,
                False,
            )
        )

        next_demand = find_field(
            group,
            (f"NextDemandU{unit_number}", "NextDemand"),
        )
        if next_demand:
            next_demand_value = next_demand[1]
            next_aprm = (
                calc.calculate_power(next_demand_value)
                if isinstance(next_demand_value, (int, float))
                and not isinstance(next_demand_value, bool)
                and next_demand_value > 0
                else None
            )
            ordered_fields.append(
                (
                    "NextAprm",
                    f"{next_aprm:.3f}" if next_aprm is not None else None,
                    True,
                )
            )
            ordered_fields.append(("NextDemand", next_demand_value, True))

        for label, source_names in (
            ("ReactorLevel", ("ReactorLevel",)),
            ("Deaerator Level", ("Deaerator Level", "Deareator Level")),
            ("Hotwell Level", ("Hotwell Level",)),
            ("Reactor Pressure", ("Reactor Pressure", "Pressure")),
            ("Reactor Temp", ("Reactor Temp",)),
        ):
            field = find_field(group, source_names)
            if field:
                ordered_fields.append((label, field[1], False))

        points_per_second = find_field(group, ("PointsPerSecond",))
        if points_per_second:
            ordered_fields.append(
                ("PointsPerSecond", points_per_second[1], False)
            )
        for label, value, bold in ordered_fields:
            display_field(output, label, value, "  ", bold)
    display_flags(output, status_flags)


def display_unit_stats(server, unit_name):
    output = unit_texts[unit_name]
    status_flags = []
    job_id = str(server.get("jobId") or "Unknown")
    job_id_parts = job_id.split("-")
    short_job_id = (
        "-".join(job_id_parts[1:3])
        if len(job_id_parts) == 5
        else job_id
    )
    output.insert(tk.END, f"Job ID: {short_job_id}\n", "title")
    output.insert(
        tk.END,
        f"\n{unit_name.replace('Unit', 'Unit ')} stats\n",
        "section",
    )
    group = (server.get("state") or {}).get(unit_name) or {}
    fields = [
        (name, value)
        for name, value in group.items()
        if name.casefold() not in main_unit_fields
    ]
    if unit_name == "Unit2":
        misc = (server.get("state") or {}).get("Misc") or {}
        fields.extend(
            (name, value)
            for name, value in misc.items()
            if name.casefold() in unit2_misc_fields
        )
    display_fields(output, fields, "  ", status_flags)
    display_flags(output, status_flags)


def display_server(server):
    display_overview(server)
    for unit_name in unit_texts:
        display_unit_stats(server, unit_name)


def update_display():
    active_countdowns.clear()
    for output in stats_texts:
        output.delete("1.0", tk.END)
    requested_job_id = job_id_entry.get().strip().casefold()

    if not requested_job_id:
        for output in stats_texts:
            output.insert(tk.END, "Enter a jobId to view that server's details.")
    else:
        response = df.load_serveroutputfile()
        if response.get("error"):
            for output in stats_texts:
                output.insert(tk.END, f"Error: {response['error']}")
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
                for output in stats_texts:
                    output.insert(tk.END, "No server found for that jobId.")
            elif len(matches) > 1:
                for output in stats_texts:
                    output.insert(
                        tk.END,
                        "Multiple servers match. Enter a longer jobId.",
                    )
            else:
                display_server(matches[0])


def update_server_list():
    response = df.load_serveroutputfile()
    server_list.delete(*server_list.get_children())
    if response.get("error"):
        server_count_label.config(text=f"Unable to load servers: {response['error']}")
        return

    data = response.get("data") or {}
    servers = data.get("servers") or []
    job_ids = sorted(
        (
            str(server.get("jobId")).strip()
            for server in servers
            if isinstance(server, dict) and server.get("jobId")
        ),
        key=str.casefold,
    )
    for index, job_id in enumerate(job_ids, start=1):
        tag = "even" if index % 2 == 0 else "odd"
        server_list.insert(
            "",
            tk.END,
            iid=str(index),
            values=(f"{index:02d}", job_id),
            tags=(tag,),
        )
    server_count_label.config(text=f"{len(job_ids)} servers")


def view_selected_server(event=None):
    selection = server_list.selection()
    if not selection:
        return
    job_id = server_list.item(selection[0], "values")[1]
    job_id_entry.delete(0, tk.END)
    job_id_entry.insert(0, job_id)
    notebook.select(details_tab)
    update_display()


def refresh_serveroutputfile():
    global server_data_received_at
    response = df.update_serveroutputfile()
    if response.get("error"):
        refresh_error = response["error"]
    else:
        server_data_received_at = time.monotonic()
        refresh_error = None

    update_server_list()
    update_display()
    if refresh_error:
        overview_text.insert(
            tk.END,
            f"\nServer refresh failed; showing cached data. Error: {refresh_error}",
        )
    root.after(60000, refresh_serveroutputfile)


def update_countdowns():
    now = time.monotonic()
    for (
        output,
        line_number,
        prefix_length,
        timer_seconds,
        received_at,
        initial_offset_seconds,
    ) in active_countdowns:
        value_start = f"{line_number}.0+{prefix_length}c"
        output.delete(value_start, f"{line_number}.end")
        elapsed_seconds = now - received_at + initial_offset_seconds
        remaining = calc.calculate_time_remaining(timer_seconds, elapsed_seconds)
        output.insert(value_start, format_countdown(remaining))
    root.after(1000, update_countdowns)


def update_linked_account_status():
    account = df.load_linked_account()
    if account.get("error"):
        account_status_label.config(text=f"Account error: {account['error']}")
        return
    if not account:
        account_status_label.config(text="No Roblox account linked.")
        roblox_username_entry.delete(0, tk.END)
        return

    username = account.get("robloxUsername") or "Unknown"
    display_name = account.get("robloxDisplayName") or username
    roblox_id = account.get("robloxId") or "Unknown"
    if not roblox_username_entry.get():
        roblox_username_entry.insert(0, username)
    account_status_label.config(
        text=f"Linked: {display_name} (@{username}, Roblox ID {roblox_id})"
    )


def link_roblox_account():
    username = roblox_username_entry.get()
    account_status_label.config(text="Looking up Roblox account...")
    root.update_idletasks()
    account = df.resolve_roblox_username(username)
    if account.get("error"):
        account_status_label.config(text=f"Could not link account: {account['error']}")
        return

    result = df.save_linked_account(account)
    if result.get("error"):
        account_status_label.config(text=f"Could not save account: {result['error']}")
        return
    update_linked_account_status()
    update_linked_presence()


def unlink_roblox_account():
    result = df.unlink_account()
    if result.get("error"):
        account_status_label.config(text=f"Could not unlink account: {result['error']}")
        return
    roblox_username_entry.delete(0, tk.END)
    account_status_label.config(text="No Roblox account linked.")


def update_linked_presence():
    if not auto_detect_var.get():
        root.after(15000, update_linked_presence)
        return

    account = df.load_linked_account()
    if not account or account.get("error"):
        root.after(15000, update_linked_presence)
        return

    roblox_id = account.get("robloxId")
    presence = df.fetch_roblox_presence(roblox_id)
    if presence.get("error"):
        account_status_label.config(
            text=f"Linked account, but presence failed: {presence['error']}"
        )
    else:
        presence_type = presence.get("userPresenceType")
        location = presence.get("lastLocation") or presence.get("location") or "Unknown"
        job_id = presence.get("gameId")
        username = account.get("robloxUsername") or "Roblox account"
        if presence_type == 2 and job_id:
            account_status_label.config(
                text=f"Linked: @{username} - in a Roblox server\nCurrent Job ID: {job_id}\nLocation: {location}"
            )
            if auto_detect_var.get():
                job_id_entry.delete(0, tk.END)
                job_id_entry.insert(0, str(job_id))
                update_display()
        elif presence_type == 2:
            account_status_label.config(
                text=f"Linked: @{username} - in a Roblox experience\nLocation: {location}"
            )
        elif presence_type == 3:
            account_status_label.config(
                text=f"Linked: @{username} - in Roblox Studio"
            )
        elif presence_type == 1:
            account_status_label.config(
                text=f"Linked: @{username} - online, not currently in an experience"
            )
        else:
            account_status_label.config(
                text=f"Linked: @{username} - offline"
            )

    root.after(15000, update_linked_presence)


tk.Button(
    servers_tab,
    text="View selected",
    command=view_selected_server,
    bg=control_bg,
    fg=text_fg,
    activebackground="#08e46b",
    activeforeground=text_fg,
).pack(anchor="e", padx=12, pady=(4, 12))

account_header = tk.Label(
    account_tab,
    text="Linked Roblox Account",
    bg=window_bg,
    fg=text_fg,
    font=("Segoe UI", 14, "bold"),
)
account_header.pack(anchor="w", padx=12, pady=(12, 8))

account_form = tk.Frame(account_tab, bg=window_bg)
account_form.pack(fill="x", padx=12)
tk.Label(
    account_form,
    text="Roblox username:",
    bg=window_bg,
    fg=text_fg,
).pack(side="left")
roblox_username_entry = tk.Entry(
    account_form,
    width=28,
    bg=control_bg,
    fg=text_fg,
    insertbackground=text_fg,
)
roblox_username_entry.pack(side="left", padx=8)

account_status_label = tk.Label(
    account_tab,
    text="No Roblox account linked.",
    bg=window_bg,
    fg=text_fg,
    justify="left",
    anchor="w",
)
account_status_label.pack(fill="x", padx=12, pady=12)

account_actions = tk.Frame(account_tab, bg=window_bg)
account_actions.pack(fill="x", padx=12)
tk.Button(
    account_actions,
    text="Link account",
    command=link_roblox_account,
    bg=control_bg,
    fg=text_fg,
    activebackground="#26764a",
    activeforeground=text_fg,
).pack(side="left")
tk.Button(
    account_actions,
    text="Open Hydrogen verification",
    command=lambda: webbrowser.open("https://hydrogen.realisticbwr.org/verify"),
    bg=control_bg,
    fg=text_fg,
    activebackground="#26764a",
    activeforeground=text_fg,
).pack(side="left", padx=8)
tk.Button(
    account_actions,
    text="Unlink",
    command=unlink_roblox_account,
    bg=control_bg,
    fg=text_fg,
    activebackground="#26764a",
    activeforeground=text_fg,
).pack(side="left")

auto_detect_var = tk.BooleanVar(value=True)
tk.Checkbutton(
    account_tab,
    text="Automatically show my current Roblox server",
    variable=auto_detect_var,
    bg=window_bg,
    fg=text_fg,
    activebackground=window_bg,
    activeforeground=text_fg,
    selectcolor=control_bg,
).pack(anchor="w", padx=12)

server_list.bind("<Double-1>", view_selected_server)
search_button.config(command=update_display)
job_id_entry.bind(
    "<Return>",
    lambda event: update_display(),
)

update_linked_account_status()
refresh_serveroutputfile()
update_countdowns()
update_linked_presence()
root.mainloop()
