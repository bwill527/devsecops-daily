from datetime import date, datetime
from operator import index
import tkinter as tk
import json
from rotation import note_index, rotation_slot
from progress import (
    load_progress,
    reviewed_topics,
    mark_reviewed,
    save_progress
)
from pathlib import Path

root = tk.Tk()
root.title("DevSecOps Daily")
root.geometry("100x100+100+100")
root.overrideredirect(True)
root.attributes("-topmost", True)

# Make the background transparent
root.configure(bg="#FF00FF")
root.attributes("-transparentcolor", "#FF00FF")

# Create the floating bubble
canvas = tk.Canvas(
    root,
    width=100,
    height=100,
    bg="#FF00FF",
    highlightthickness=0
)

canvas.pack()

bubble_circle = canvas.create_oval(
    5, 5, 95, 95,
    fill="#2563EB",
    outline="#60A5FA",
    width=3
)

bubble_text = canvas.create_text(
    50, 50,
    text="DEV\nSEC",
    fill="white",
    font=("Segoe UI", 14, "bold")
)

# Right-click to close the application


# Load study notes from JSON
notes_path = Path(__file__).with_name("notes.json")

with notes_path.open("r", encoding="utf-8") as file:
    notes = json.load(file)

# Study topic rotation settings
ROTATION_MINUTES = 0


def daily_note_index(day):
    return note_index(
        datetime(day.year, day.month, day.day),
        len(notes)
    )


def active_note_index():
    return note_index(
        datetime.now(),
        len(notes),
        ROTATION_MINUTES
    )


last_rotation_date = date.today()

last_rotation_slot = rotation_slot(
    datetime.now(),
    ROTATION_MINUTES
)

current_note = active_note_index()
study_window = None
# Update the bubble based on today's topic
def update_bubble_color():
    index = active_note_index()  
    note = notes[index]

    canvas.itemconfig(
        bubble_circle,
        fill=note["color"],
        outline="white"
    )

    canvas.itemconfig(
        bubble_text,
        fill="#111827"
    )


# Set the initial bubble color
update_bubble_color()

def open_study_window():
    global study_window

    if study_window is not None and study_window.winfo_exists():
        study_window.destroy()
        return

    study_window = tk.Toplevel(root)
    study_window.title("DevSecOps Daily")
    study_window.geometry("450x620")
    study_window.configure(bg="#111827")
    study_window.attributes("-topmost", True)

    tk.Label(
        study_window,
        text="DevSecOps Daily",
        font=("Segoe UI", 20, "bold"),
        bg="#111827",
        fg="#60A5FA"
    ).pack(pady=15)

    title_label = tk.Label(
        study_window,
        font=("Segoe UI", 16, "bold"),
        bg="#111827",
        wraplength=410
    )
    title_label.pack(pady=10)

    # Navigation area
    navigation = tk.Frame(
        study_window,
        bg="#111827"
    )
    navigation.pack(
        side="bottom",
        fill="x",
        padx=15,
        pady=15
    )

    navigation.columnconfigure(1, weight=1)

    progress_label = tk.Label(
        navigation,
        bg="#111827",
        fg="white"
    )
    progress_label.grid(row=0, column=1)
    # Daily review progress area
    review_frame = tk.Frame(
        study_window,
        bg="#111827"
    )

    review_frame.pack(
        side="bottom",
        fill="x",
        padx=15,
        pady=5
    )

    review_status = tk.Label(
        review_frame,
        text="Reviewed Today: 0 of 5",
        font=("Segoe UI", 11, "bold"),
        bg="#111827",
        fg="#4ADE80"
    )

    review_status.pack(pady=5)

    review_button = tk.Button(
        review_frame,
        text="Mark as Reviewed",
        font=("Segoe UI", 11, "bold"),
        bg="#16A34A",
        fg="white",
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=8,
        state="disabled"
    )

    review_button.pack(fill="x", pady=5)

    # Study content area
    content_frame = tk.Frame(
        study_window,
        bg="#111827"
    )
    content_frame.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    scrollbar = tk.Scrollbar(content_frame)
    scrollbar.pack(side="right", fill="y")

    text_area = tk.Text(
        content_frame,
        wrap="word",
        bg="#1F2937",
        fg="white",
        font=("Segoe UI", 11),
        padx=12,
        pady=12,
        relief="flat",
        yscrollcommand=scrollbar.set
    )

    text_area.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.config(command=text_area.yview)

    # Display the selected study note
    def display_note():
        note = notes[current_note]

        title_label.config(
            text=note["title"],
            fg=note["color"]
        )

        progress_label.config(
            text=f"{current_note + 1} of {len(notes)}"
        )

        text_area.config(state="normal")
        text_area.delete("1.0", tk.END)

        text_area.insert(
            "1.0",
            "\n\n".join(note["content"])
        )

        text_area.config(state="disabled")
        text_area.yview_moveto(0)
        today = date.today().isoformat()

        reviewed = reviewed_topics(
            study_progress,
            today
        )

        available_topics = {
            item["title"] for item in notes
        }

        completed = len(
            reviewed & available_topics
        )

        review_status.config(
            text=f"Reviewed Today: {completed} of {len(notes)}",
            fg="#4ADE80"
        )

        already_reviewed = note["title"] in reviewed

        review_button.config(
            text="Reviewed Today" if already_reviewed else "Mark as Reviewed",
            state="disabled" if already_reviewed else "normal"
        )
    def mark_current_reviewed():
        global study_progress

        today = date.today().isoformat()

        updated = mark_reviewed(
            study_progress,
            today,
            notes[current_note]["title"]
        )

        try:
            save_progress(
                progress_file,
                updated
            )

        except OSError:
            review_status.config(
                text="Unable to save progress.",
                fg="#F87171"
            )
            return

        study_progress = updated
        display_note()

    review_button.config(
        command=mark_current_reviewed
    )
    # Change study topics
    def change_note(direction):
        global current_note

        current_note = (
            current_note + direction
        ) % len(notes)

        display_note()

    tk.Button(
        navigation,
        text="Previous",
        command=lambda: change_note(-1),
        bg="#2563EB",
        fg="white",
        padx=15
    ).grid(row=0, column=0)

    tk.Button(
        navigation,
        text="Next",
        command=lambda: change_note(1),
        bg="#2563EB",
        fg="white",
        padx=15
    ).grid(row=0, column=2)
    study_window.bind(
        "<<DailyNoteChanged>>",
        lambda event: display_note()
    )
    display_note()
# Make the bubble draggable
def start_drag(event):
    root.drag_x = event.x_root - root.winfo_x()
    root.drag_y = event.y_root - root.winfo_y()
    root.press_x = event.x_root
    root.press_y = event.y_root
    root.dragging = False


def move_bubble(event):
    if (
        abs(event.x_root - root.press_x) > 5
        or abs(event.y_root - root.press_y) > 5
    ):
        root.dragging = True

    if root.dragging:
        x = event.x_root - root.drag_x
        y = event.y_root - root.drag_y
        root.geometry(f"+{x}+{y}")


def release_bubble(event):
    if not root.dragging:
        open_study_window()


canvas.bind("<ButtonPress-1>", start_drag)
canvas.bind("<B1-Motion>", move_bubble)
canvas.bind("<ButtonRelease-1>", release_bubble)
# Daily study reminder
reminder_window = None


def show_daily_reminder():
    global reminder_window

    if reminder_window is not None and reminder_window.winfo_exists():
        return

    note = notes[active_note_index()]

    reminder_window = tk.Toplevel(root)
    reminder_window.title("Daily Study Reminder")
    reminder_window.geometry("360x230")
    reminder_window.configure(bg="#111827")
    reminder_window.attributes("-topmost", True)

    tk.Label(
        reminder_window,
        text="Time to Study!",
        font=("Segoe UI", 20, "bold"),
        bg="#111827",
        fg="#60A5FA"
    ).pack(pady=15)

    tk.Label(
        reminder_window,
        text="Today's DevSecOps Topic",
        bg="#111827",
        fg="white"
    ).pack()

    tk.Label(
        reminder_window,
        text=note["title"],
        font=("Segoe UI", 14, "bold"),
        bg="#111827",
        fg=note["color"],
        wraplength=330
    ).pack(pady=10)

    def review_today():
        global current_note

        current_note = active_note_index()
        reminder_window.destroy()

        if study_window is not None and study_window.winfo_exists():
            study_window.event_generate(
                "<<DailyNoteChanged>>"
            )
            study_window.lift()
        else:
            open_study_window()

    tk.Button(
        reminder_window,
        text="Review Now",
        command=review_today,
        bg="#2563EB",
        fg="white",
        padx=20,
        pady=5
    ).pack(pady=5)

    tk.Button(
        reminder_window,
        text="Dismiss",
        command=reminder_window.destroy
    ).pack()
# Check for a new day
def check_daily_rotation():
    global current_note
    global last_rotation_slot

    now = datetime.now()

    new_slot = rotation_slot(
        now,
        ROTATION_MINUTES
    )

    if new_slot != last_rotation_slot:
        last_rotation_slot = new_slot

        current_note = note_index(
            now,
            len(notes),
            ROTATION_MINUTES
        )

        update_bubble_color()

        if study_window is not None and study_window.winfo_exists():
            study_window.event_generate(
                "<<DailyNoteChanged>>"
            )

    root.after(60000, check_daily_rotation)
 # Daily reminder settings
REMINDER_HOUR = 8
REMINDER_MINUTE = 0

# Store reminder history outside the project
state_folder = Path.home() / ".devsecops-daily"
# Load saved study progress
progress_file = state_folder / "progress.json"
study_progress = load_progress(progress_file)
state_file = state_folder / "last_reminder.txt"
# Application settings file
settings_file = state_folder / "settings.json"

# Load saved reminder preferences
try:
    settings_data = json.loads(
        settings_file.read_text(encoding="utf-8")
    )

    saved_hour = settings_data.get(
        "reminder_hour", 8
    )

    saved_minute = settings_data.get(
        "reminder_minute", 0
    )

    if type(saved_hour) is int and 0 <= saved_hour <= 23:
        REMINDER_HOUR = saved_hour

    if type(saved_minute) is int and 0 <= saved_minute <= 59:
        REMINDER_MINUTE = saved_minute

    saved_rotation = settings_data.get(
        "rotation_minutes", 0
    )

    if type(saved_rotation) is int and saved_rotation in (0, 30, 60, 120):
        ROTATION_MINUTES = saved_rotation

except (OSError, ValueError, AttributeError):
    pass


# Apply the saved rotation preference
last_rotation_slot = rotation_slot(
    datetime.now(),
    ROTATION_MINUTES
)

current_note = active_note_index()
update_bubble_color()
    
try:
    last_reminder_date = state_file.read_text(
        encoding="utf-8"
    ).strip()
except OSError:
    last_reminder_date = ""

# Start the daily reminder scheduler
def check_daily_reminder():
    global last_reminder_date

    now = datetime.now()
    today = now.date().isoformat()

    reminder_time = (
        REMINDER_HOUR,
        REMINDER_MINUTE
    )

    current_time = (
        now.hour,
        now.minute
    )

    if (
        current_time >= reminder_time
        and last_reminder_date != today
    ):
        show_daily_reminder()
        last_reminder_date = today

        try:
            state_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            state_file.write_text(
                today,
                encoding="utf-8"
            )

        except OSError as error:
            print(f"Reminder history error: {error}")

    root.after(60000, check_daily_reminder)
root.after(1000, check_daily_reminder)   

# Application settings
settings_window = None


def show_settings():
    global settings_window

    if settings_window is not None and settings_window.winfo_exists():
        settings_window.lift()
        return

    settings_window = tk.Toplevel(root)
    settings_window.title("DevSecOps Settings")
    settings_window.geometry("420x420")
    settings_window.configure(bg="#0F172A")
    settings_window.attributes("-topmost", True)

    tk.Label(
        settings_window,
        text="Settings",
        font=("Segoe UI", 20, "bold"),
        bg="#0F172A",
        fg="#60A5FA"
    ).pack(pady=15)

    tk.Label(
        settings_window,
        text="Daily Reminder Time (24-hour format)",
        bg="#0F172A",
        fg="white",
        font=("Segoe UI", 11)
    ).pack(pady=10)

    hour_var = tk.StringVar(value=str(REMINDER_HOUR))
    minute_var = tk.StringVar(
        value=f"{REMINDER_MINUTE:02d}"
    )

    time_frame = tk.Frame(
        settings_window,
        bg="#0F172A"
    )
    time_frame.pack(pady=10)

    tk.Entry(
        time_frame,
        textvariable=hour_var,
        width=4,
        justify="center",
        font=("Segoe UI", 16),
        bg="#1E293B",
        fg="white",
        insertbackground="white"
    ).pack(side="left")

    tk.Label(
        time_frame,
        text=":",
        bg="#0F172A",
        fg="white",
        font=("Segoe UI", 16)
    ).pack(side="left", padx=5)

    tk.Entry(
        time_frame,
        textvariable=minute_var,
        width=4,
        justify="center",
        font=("Segoe UI", 16),
        bg="#1E293B",
        fg="white",
        insertbackground="white"
    ).pack(side="left")

    # Study topic rotation settings
    tk.Label(
        settings_window,
        text="Study Topic Rotation",
        font=("Segoe UI", 11, "bold"),
        bg="#0F172A",
        fg="white"
    ).pack(pady=(15, 8))

    rotation_var = tk.IntVar(
        value=ROTATION_MINUTES
    )

    rotation_frame = tk.Frame(
        settings_window,
        bg="#0F172A"
    )

    rotation_frame.pack(pady=5)

    rotation_options = [
        ("Daily", 0),
        ("30 min", 30),
        ("60 min", 60),
        ("2 hrs", 120)
    ]

    for label, value in rotation_options:
        tk.Radiobutton(
            rotation_frame,
            text=label,
            variable=rotation_var,
            value=value,
            indicatoron=False,
            font=("Segoe UI", 10, "bold"),
            bg="#1E293B",
            fg="white",
            selectcolor="#2563EB",
            activebackground="#334155",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=8,
            cursor="hand2"
        ).pack(side="left", padx=3)
    status_label = tk.Label(
        settings_window,
        text="",
        bg="#0F172A",
        fg="#4ADE80",
        wraplength=340
    )
    status_label.pack(pady=10)

    def save_settings():
        global REMINDER_HOUR, REMINDER_MINUTE
        global ROTATION_MINUTES
        global current_note, last_rotation_slot

        try:
            hour = int(hour_var.get())
            minute = int(minute_var.get())
            interval = rotation_var.get()

            if not 0 <= hour <= 23 or not 0 <= minute <= 59:
                raise ValueError

            if interval not in (0, 30, 60, 120):
                raise ValueError

        except (ValueError, tk.TclError):
            status_label.config(
                text="Enter valid settings.",
                fg="#F87171"
            )
            return

        preferences = {
            "reminder_hour": hour,
            "reminder_minute": minute,
            "rotation_minutes": interval
        }

        try:
            state_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            settings_file.write_text(
                json.dumps(preferences, indent=2),
                encoding="utf-8"
            )

            previous_interval = ROTATION_MINUTES

            REMINDER_HOUR = hour
            REMINDER_MINUTE = minute
            ROTATION_MINUTES = interval

            if previous_interval != ROTATION_MINUTES:
                last_rotation_slot = rotation_slot(
                    datetime.now(),
                    ROTATION_MINUTES
                )

                current_note = active_note_index()
                update_bubble_color()

                if study_window is not None and study_window.winfo_exists():
                    study_window.event_generate(
                        "<<DailyNoteChanged>>"
                    )

            status_label.config(
                text="Settings saved successfully!",
                fg="#4ADE80"
            )

        except OSError:
            status_label.config(
                text="Unable to save settings.",
                fg="#F87171"
            )
            

    tk.Button(
        settings_window,
        text="Save Settings",
        command=save_settings,
        bg="#2563EB",
        fg="white",
        font=("Segoe UI", 11, "bold"),
        relief="flat",
        padx=25,
        pady=10,
        cursor="hand2"
    ).pack(pady=10)
  # Study progress dashboard
progress_window = None


def show_progress_dashboard():
    global progress_window

    if progress_window is not None and progress_window.winfo_exists():
        progress_window.lift()
        return

    progress_window = tk.Toplevel(root)
    progress_window.title("Study Progress")
    progress_window.geometry("420x440")
    progress_window.configure(bg="#0F172A")
    progress_window.attributes("-topmost", True)

    window = progress_window

    tk.Label(
        window,
        text="Study Progress",
        font=("Segoe UI", 20, "bold"),
        bg="#0F172A",
        fg="#60A5FA"
    ).pack(pady=15)

    date_label = tk.Label(
        window,
        bg="#0F172A",
        fg="white"
    )
    date_label.pack()

    summary_label = tk.Label(
        window,
        font=("Segoe UI", 16, "bold"),
        bg="#0F172A",
        fg="#4ADE80"
    )
    summary_label.pack(pady=10)

    # Progress bar
    bar = tk.Canvas(
        window,
        width=350,
        height=12,
        bg="#334155",
        highlightthickness=0
    )
    bar.pack(pady=10)

    progress_bar = bar.create_rectangle(
        0, 0, 0, 12,
        fill="#4ADE80",
        outline=""
    )

    # Topic completion list
    topic_frame = tk.Frame(
        window,
        bg="#0F172A"
    )

    topic_frame.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    topic_rows = []

    for note in notes:
        row = tk.Frame(
            topic_frame,
            bg="#1E293B"
        )

        row.pack(fill="x", pady=3)

        tk.Label(
            row,
            text=note["title"],
            font=("Segoe UI", 10, "bold"),
            bg="#1E293B",
            fg=note["color"],
            wraplength=240,
            justify="left"
        ).pack(side="left", padx=10, pady=8)

        status = tk.Label(
            row,
            bg="#1E293B",
            font=("Segoe UI", 10)
        )

        status.pack(side="right", padx=10)

        topic_rows.append((note["title"], status))

    def refresh_dashboard():

        if not window.winfo_exists():
            return

        today = date.today()

        completed = reviewed_topics(
            study_progress,
            today.isoformat()
        )

        count = sum(
            note["title"] in completed
            for note in notes
        )

        percentage = round(
            count / len(notes) * 100
        )

        date_label.config(
            text=today.strftime("%A, %B %d")
        )

        summary_label.config(
            text=f"{count} of {len(notes)} reviewed - {percentage}%"
        )

        bar.coords(
            progress_bar,
            0, 0,
            350 * count / len(notes),
            12
        )

        for title, status in topic_rows:
            status.config(
                text="Reviewed" if title in completed else "Pending",
                fg="#4ADE80" if title in completed else "#94A3B8"
            )

        root.after(1000, refresh_dashboard)

    refresh_dashboard()  
# Bubble right-click menu
context_menu = tk.Menu(root, tearoff=0)

context_menu.add_command(
    label="Open / Close Study Notes",
    command=open_study_window
)

context_menu.add_command(
    label="Show Study Reminder",
    command=show_daily_reminder
)

context_menu.add_command(
    label="Settings",
    command=show_settings
)
context_menu.add_command(
    label="Study Progress",
    command=show_progress_dashboard
)
context_menu.add_separator()

context_menu.add_command(
    label="Exit",
    command=root.destroy
)


def show_context_menu(event):

    # Close any existing popup
    existing = getattr(root, "menu_popup", None)

    if existing is not None and existing.winfo_exists():
        existing.destroy()

    # Create a modern popup window
    popup = tk.Toplevel(root)
    root.menu_popup = popup

    popup.overrideredirect(True)
    popup.attributes("-topmost", True)
    popup.configure(bg="#334155")

    container = tk.Frame(
        popup,
        bg="#0F172A",
        padx=10,
        pady=10
    )

    container.pack(
        fill="both",
        expand=True,
        padx=1,
        pady=1
    )

    tk.Label(
        container,
        text="DevSecOps Daily",
        font=("Segoe UI", 13, "bold"),
        bg="#0F172A",
        fg="#60A5FA"
    ).pack(anchor="w", pady=(0, 10))

    def run_action(index):
        popup.destroy()
        context_menu.invoke(index)

    # Build the menu using existing commands
    for index in range(context_menu.index("end") + 1):

        if context_menu.type(index) == "separator":
            tk.Frame(
                container,
                bg="#334155",
                height=1
            ).pack(fill="x", pady=5)

        elif context_menu.type(index) == "command":

            label = context_menu.entrycget(
                index, "label"
            )

            tk.Button(
                container,
                text=label,
                command=lambda i=index: run_action(i),
                font=("Segoe UI", 11),
                bg="#0F172A",
                fg="#F87171" if label == "Exit" else "#FFFFFF",
                activebackground="#334155",
                activeforeground="#FFFFFF",
                relief="flat",
                borderwidth=0,
                cursor="hand2",
                anchor="w",
                padx=12,
                pady=8
            ).pack(fill="x")

    # Position the popup near the mouse
    popup.geometry(
        f"+{event.x_root}+{event.y_root}"
    )

    def dismiss_if_unfocused():
        if popup.winfo_exists():
            focused = popup.focus_displayof()

            if focused is None or focused.winfo_toplevel() != popup:
                popup.destroy()

    popup.bind(
        "<FocusOut>",
        lambda event: popup.after_idle(
            dismiss_if_unfocused
        )
    )

    popup.bind(
        "<Escape>",
        lambda event: popup.destroy()
    )

    popup.focus_force()
   

canvas.bind("<Button-3>", show_context_menu)

root.mainloop()