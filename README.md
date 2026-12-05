# Student-Event-Management-Tracker
# Student-Event-Management-System
University of Technology Jamaica  
Faculty of Engineering and Computing  
CNS1001: Contemporary Programming

# UTech Student Event & Inventory Management System

A Python program for managing student events, registrations, attendance, and event equipment at UTech.

## Group Members

- Chadrick Thompson - 2405303
- Gillian Gordon - 2607024
- Ashanti Powell- 2106636
- Sanique Christian-2401824

---

## Problem Statement

Student organisations at UTECH run events such as fairs, workshops, and career days. Tracking who registered, who actually attended, and what equipment is assigned to which event is often done on paper or in scattered spreadsheets. This leads to common mistakes: events that are over-booked, the same student being registered twice, attendance that is never recorded, along with a plethora of other issues.

Our system keeps everything in one place. It refuses registrations once an event is full, blocks duplicate registrations, records attendance as present, absent, or not attended, and keeps a live count of how much equipment is available, so the same item cannot be given to two events at once. It also produces reports so that the administrator does not have to count by hand.

It is a realistic problem on our own campus, and it gave us a project that naturally uses the concepts from the course: functions, loops, conditionals, dictionaries, input validation, exception handling, and file handling.

This program is best suited for a single administrator, such as a student affairs officer or a society executive, who is responsible for organising events and the equipment used at them.

---

## Program Description

### What the program does:

The administrator logs in and then uses a menu to manage events, register students, record attendance, manage inventory, and view reports. Everything is saved to CSV files so the data is still there the next time the program is opened.

The project has two versions that follow the same rules and share the same data files:

| Version | File | How it is used |
|---|---|---|
| Menu-driven | `project.py` | Type numbers and answers in the terminal |
| Graphical (GUI) | `gui.py` | Click through tabs, tables, and forms (tkinter) |

### Main features:

1. **Login:** administrator username and password with a maximum of three attempts.
2. **Manage events:** create, view all, search, edit, delete, and view the full details of one event.
3. **Register students:** records student ID, full name, and email; checks the student is not already registered and that the event still has space.
4. **Manage attendance:** each student is marked Present, Absent or Not Recorded.
5. **Manage inventory:** add new items, restock, allocate items to events and return them. Stock can never go below zero or above the item's total. (The GUI can also set an item's total quantity directly.)
6. **Generate reports:** total events created, students registered per event, available spaces, number present and absent, attendance percentages, and an inventory status table.
7. **Save and exit:** data is written to `events_data.csv` and `inventory_data.csv`. The GUI also saves automatically after every change.

---

## Programming Concepts Used

### Functions

The program is built from small functions that each do one job, and every function receives the data it needs as parameters instead of using global variables. Examples: `login()` returns `True` or `False`; `create_event(events)` adds an event; `delete_event(events, inventory)` changes both dictionaries; `view_reports(events, inventory)` only reads them. Reusable helper functions avoid repeated code. For example, `prompt_validated()` is used for event IDs, names, dates, student IDs, names, emails, and item codes, and it receives the checking function as a parameter. The file is split up into four parts, so each group member had a set of functions.

### Loops

`while True` loops are used for input and menus: a prompt repeats until the answer is acceptable, and each menu repeats until the user chooses to leave. For loops go through dictionaries to print events and items, count attendance, and return stock when an event is deleted. `enumerate()` numbers the students in the attendance list so the user can choose one by number.

### Conditionals

`if / elif / else` chains handle the main menu, check whether an event or item exists, stop registration when an event is full (`current_count >= limit`), choose between allocating and returning stock, and pick the stock label (OUT OF STOCK, LOW STOCK or OK). A conditional also protects the percentage calculation so the program never divides by zero:

```python
if recorded > 0:
    attendance_pct = present / recorded * 100
else:
    attendance_pct = 0.0
```

### Lists and dictionaries

Nested dictionaries are the main data structure. They were chosen because every event and every item has a unique ID, so it can be found directly (`events["EVT101"]`) instead of searching through a list. Inside each event, `students`, `attendance`, and `allocated_items` are dictionaries too. Lists are used for `VALID_STATUSES` (so menu choice 1, 2, or 3 maps to a status) and for `list(ev["students"].keys())` so the numbers on screen match the right students.

### Input validation

All inputs went through shared functions, so every part of the program is protected in the same way.

- `prompt_non_empty_string()` rejects blank input.
- `prompt_int()` rejects blank input, non-numbers, and numbers outside a minimum and maximum.
- `prompt_validated()` keeps asking until a validator function accepts the value.
- The `is_valid_..` function uses regular expressions and rules on length and characters. For example, an event ID must be 2-5 letters followed by 1-5 digits, and a date must be a real calendar date in YYYY-MM-DD format that is today or later.
- Limits (`MAX_CAPACITY = 5000`, `MAX_ITEM_QTY = 10000`) reject unrealistic numbers.

| Field | Rule | Example |
|---|---|---|
| Event ID | 2-5 letters followed by 1-5 digits | `EVT101` |
| Event name | 3-60 characters, at least one letter, basic punctuation only | `Tech Fair 2030` |
| Event date | Real date as YYYY-MM-DD, today or later | `2030-01-15` |
| Capacity | Whole number from 1 to 5000 | `50` |
| Student ID | 5-10 letters/digits with at least one digit | `2012345` |
| Full name | First and last name; letters and `. ' -` only | `Mary-Ann O'Neil` |
| Email | Standard format with a real domain ending | `name@utech.edu.jm` |
| Item code | 2-6 letters followed by 1-4 digits | `MIC01` |
| Item name | 2-40 characters, at least one letter | `Wireless Microphone` |
| Category | 2-30 letters (spaces, `&`, `/`, `-` allowed) | `Audio` |
| Item quantity | Whole number from 1 to 10000 | `20` |

### try / except

- `prompt_int()` wraps `int(raw)` in `try` and catches `ValueError`, so typing letters shows a message instead of crashing. It also catches `EOFError` and `KeyboardInterrupt` (Ctrl+D / Ctrl+C) and returns `None`, which callers treat as "cancel".
- `is_valid_event_date()` catches `ValueError` from `datetime.strptime` to reject impossible dates such as 2030-02-30.
- `load_data()` catches `OSError`, `csv.Error` and `ValueError` while reading, so a damaged or unreadable file produces a warning and an empty dataset instead of a crash.
- `save_data()` catches `OSError` and reports the problem if the files cannot be written.

### File handling

The program uses the `csv` module with `with open(...)` blocks, so files are always closed properly. `save_data()` writes a header row and one row per event or item using `csv.DictWriter`. `load_data()` reads them back with `csv.DictReader`, checks `os.path.exists()` first (so the very first run starts empty), and cleans up the values (for example, available stock is forced to stay between 0 and the total).

---

## How to Run the Program

**Python version:** the program was tested with Python 3.12.3. It needs Python 3.9 or newer.

1. **Install Python** if it is not already installed. Check the version by opening a terminal and typing `python --version`
2. **Get the files.** Download the project as a ZIP from GitHub and extract it, or clone it with `git clone <repository-url>`.
3. **Open a terminal in the project folder** (the folder that contains `project.py`). For example: `cd path/to/project-folder`.
4. **Run the console version:**
   ```
   python project.py
   ```
5. **Or run the graphical version:**
   ```
   python gui.py
   ```
   `gui.py` imports `project.py`, so keep both files in the same folder.
6. **Log in** with the default administrator account:

   | Username | Password |
   |---|---|
   | `admin` | `utech123` |

   These are constants at the top of `project.py` (`ADMIN_USERNAME`, `ADMIN_PASSWORD`).
7. Follow the menu (console) or click the tabs (GUI). Choose **6. Save & Exit** in the console version, or the **Save & Exit** button in the GUI, when you are finished.

---

## G. Required Libraries

Only the Python standard library is used. There is nothing to install with `pip`.

| Library | Used in | Why we used it |
|---|---|---|
| `csv` | `project.py` | Read and write the events and inventory data files |
| `os` | `project.py` | `os.path.exists()` checks whether a data file exists before loading it |
| `re` | `project.py` | Regular expressions that validate IDs, names, dates, and emails |
| `datetime` | `project.py`, `gui.py` | Check that a date is real and not in the past; show the save time in the GUI |
| `typing` | `project.py` | Type hints (`Dict`, `Any`, `Optional`) that document what each function expects and returns |
| `tkinter` (with `ttk`, `messagebox`, `simpledialog`) | `gui.py` | Windows, tabs, tables, forms, pop-up messages and dialog boxes for the GUI |

---

## H. Sample Inputs and Outputs

The examples below are real runs of `project.py`. The text after each prompt is what the user typed. Some repeated menu text has been shortened.

### Sample 1: Login and creating an event (with invalid inputs)

```
==============================================
   UTech Event & Inventory System - Login
==============================================
Username: admin
Password: utech123
Login successful. Welcome, Administrator!

==============================================
 Student Event & Inventory Management System
==============================================
1. Manage Events
2. Register Student
3. Manage Attendance
4. Generate Reports
5. Manage Inventory
6. Save & Exit
Select an option (1-6): 1

--- Manage Events ---
1. Create Event
2. View All Events
3. Search Event
4. Edit Event
5. Delete Event
6. View Event Details
0. Back to Main Menu
Select an option (0-6): 1

--- Create New Event ---
Enter Event ID (e.g., EVT101): --
Error: Event ID must be 2-5 letters followed by 1-5 digits (e.g., EVT101).
Enter Event ID (e.g., EVT101): EVT101
Enter Event Name: Tech Fair
Enter Event Date (YYYY-MM-DD, e.g., 2026-12-10): 2030-02-30
Error: Enter a real date as YYYY-MM-DD that is today or later.
Enter Event Date (YYYY-MM-DD, e.g., 2026-12-10): 2030-01-15
Enter Maximum Registration Limit (1-5000): 0
Error: Value must be at least 1.
Enter Maximum Registration Limit (1-5000): 5001
Error: Value must be at most 5000.
Enter Maximum Registration Limit (1-5000): 2
Event 'Tech Fair' (EVT101) created with limit 2.
```

### Sample 2: Registering students (validation, duplicates and capacity)

```
--- Register Student ---
Enter Event ID: EVT101
Enter Student ID (5-10 letters/digits, e.g., 2012345): 12
Error: Student ID must be 5-10 letters/digits with at least one digit, no spaces or symbols.
Enter Student ID (5-10 letters/digits, e.g., 2012345): 2012345
Enter Full Name (first and last name): John
Error: Enter first and last name using letters only (. ' - allowed), max 50 characters.
Enter Full Name (first and last name): John Brown
Enter Email Address: bad@
Error: Invalid email format (example: name@utech.edu.jm).
Enter Email Address: john@utech.edu.jm
Registered 'John Brown' (2012345) for 'Tech Fair'. Spots remaining: 1/2.

--- Register Student ---
Enter Event ID: EVT101
Enter Student ID (5-10 letters/digits, e.g., 2012345): 2012345
Student '2012345' is already registered for 'Tech Fair'.

--- Register Student ---
Enter Event ID: EVT101
Enter Student ID (5-10 letters/digits, e.g., 2012345): 2012346
Enter Full Name (first and last name): Mary Smith
Enter Email Address: mary@utech.edu.jm
Registered 'Mary Smith' (2012346) for 'Tech Fair'. Spots remaining: 0/2.

--- Register Student ---
Enter Event ID: EVT101
Registration closed: 'Tech Fair' is at full capacity (2/2).
```

### Sample 3: Recording attendance and viewing the report

```
--- Manage Attendance ---
Enter Event ID: EVT101

Students registered for Tech Fair (EVT101):
  1. John Brown (2012345) - Not Recorded
  2. Mary Smith (2012346) - Not Recorded
Enter student number to update attendance (or 0 to finish): 1
  1. Present
  2. Absent
  3. Not Recorded
Select status (1-3): 1
Attendance for 'John Brown' set to Present.

Students registered for Tech Fair (EVT101):
  1. John Brown (2012345) - Present
  2. Mary Smith (2012346) - Not Recorded
Enter student number to update attendance (or 0 to finish): 2
Select status (1-3): 2
Attendance for 'Mary Smith' set to Absent.
Enter student number to update attendance (or 0 to finish): 0

Select an option (1-6): 4

=== EVENTS & ATTENDANCE REPORT ===
Total events created: 1

[EVT101] Tech Fair | Date: 2030-01-15
    Registered: 2/2 | Available spaces: 0
    Present: 1 | Absent: 1 | Not Recorded: 0
    Attendance percentage: 50.0% (of students with a recorded status)
    Allocated Inventory: None

=== INVENTORY STATUS REPORT ===
No inventory items recorded.
```

### Sample 4: Inventory allocation

```
--- Add / Restock Inventory Item ---
Enter Item Code (e.g., MIC01, TENT02): MIC01
Enter Item Name: Microphone
Enter Category (e.g., Audio, Seating, Signage): Audio
Enter Total Quantity (1-10000): 5
Added item 'Microphone' (MIC01) with 5 unit(s) available.

--- Allocate or Return Event Inventory ---
Enter Event ID: EVT101
1. Allocate item(s) to event
2. Return allocated item(s) from event
Select action (1 or 2): 1
Enter Item Code: MIC01
Enter quantity to allocate (Available: 5): 9
Error: Value must be at most 5.
Enter quantity to allocate (Available: 5): 3
Allocated 3 x 'Microphone' to 'Tech Fair'. Remaining available stock: 2.

=== INVENTORY STATUS REPORT ===
[MIC01] Microphone (Audio) | Available: 2/5 | Status: LOW STOCK
```

### Sample 5: Login failure

```
Username: a
Password: b
Invalid username or password. Attempts left: 2
Username: a
Password: b
Invalid username or password. Attempts left: 1
Username: a
Password: b
Invalid username or password. Attempts left: 0
Too many failed attempts. Access denied.
```

---

## Manual Testing and Validation

All console tests below were run on `project.py` with Python 3.12.3, starting from empty data files unless noted. Dates use 2030 so that they are not in the past.

| Test Case | Input | Expected Output | Actual Output | Result |
|---|---|---|---|---|
| T1 Valid login | `admin` / `utech123` | Login succeeds and the main menu is shown | `Login successful. Welcome, Administrator!` Then the menu | Pass |
| T2 Invalid login (wrong password) | `admin` / `wrong` | Error with attempts left | `Invalid username or password. Attempts left: 2` | Pass |
| T3 Three failed logins | Wrong details three times | Access denied and program ends | `Too many failed attempts. Access denied.` | Pass |
| T4 Valid menu choice | `1` | Manage Events menu opens | Manage Events menu displayed | Pass |
| T5 Invalid menu choice (out of range) | `9` | Error message | `Error: Value must be at most 6.` | Pass |
| T6 Invalid menu choice (not a number) | `abc` | Error message | `Error: Invalid integer. Please enter whole numbers only.` | Pass |
| T7 Empty input | (press Enter only) | Error message, prompt repeats | `Error: Please enter a valid number (cannot be blank).` | Pass |
| T8 Invalid event ID | `--` | Error message, prompt repeats | `Error: Event ID must be 2-5 letters followed by 1-5 digits (e.g., EVT101).` | Pass |
| T9 Impossible date | `2030-02-30` | Error message | `Error: Enter a real date as YYYY-MM-DD that is today or later.` | Pass |
| T10 Boundary: capacity below minimum | `0` | Error message | `Error: Value must be at least 1.` | Pass |
| T11 Boundary: capacity above maximum | `5001` | Error message | `Error: Value must be at most 5000.` | Pass |
| T12 Valid event | `EVT101`, `Tech Fair`, `2030-01-15`, `2` | Event created | `Event 'Tech Fair' (EVT101) created with limit 2.` | Pass |
| T13 Invalid student ID (too short) | `12` | Error message | `Error: Student ID must be 5-10 letters/digits with at least one digit, no spaces or symbols.` | Pass |
| T14 Invalid name (one word) | `John` | Error message | `Error: Enter first and last name using letters only (. ' - allowed), max 50 characters.` | Pass |
| T15 Invalid email | `bad@` | Error message | `Error: Invalid email format (example: name@utech.edu.jm).` | Pass |
| T16 Valid registration | `2012345`, `John Brown`, `john@utech.edu.jm` | Student registered, spaces shown | `Registered 'John Brown' (2012345) for 'Tech Fair'. Spots remaining: 1/2.` | Pass |
| T17 Duplicate registration | `2012345` again | Registration refused | `Student '2012345' is already registered for 'Tech Fair'.` | Pass |
| T18 Event at full capacity | Register a third student | Registration refused | `Registration closed: 'Tech Fair' is at full capacity (2/2).` | Pass |
| T19 Mark attendance | Student `1`, status `1` | Status saved | `Attendance for 'John Brown' set to Present.` | Pass |
| T20 Attendance percentage | 1 Present, 1 Absent | 50.0% | `Attendance percentage: 50.0% (of students with a recorded status)` | Pass |
| T21 Boundary: no attendance recorded | Report with all students Not Recorded | 0.0% and no crash | `Present: 0 \| Absent: 0 \| Not Recorded: 2` and `Attendance percentage: 0.0%` | Pass |
| T22 Allocate more than available | `9` (only 5 in stock) | Error message | `Error: Value must be at most 5.` | Pass |
| T23 Valid allocation | `3` | Stock reduced | `Allocated 3 x 'Microphone' to 'Tech Fair'. Remaining available stock: 2.` | Pass |
| T24 Invalid delete confirmation | `maybe`, then `no` | Error, then delete cancelled | `Error: Please answer 'yes' or 'no'.` then `Delete cancelled.` | Pass |
| T25 Data saved between runs | Create event, choose 6, run program again, view reports | Event still present | `Total events created: 1` and `[EVT101] Tech Fair` shown after restart | Pass |

(T1 == Test 1)

---

## Challenges and Lessons Learned

**Challenge 1: input validation was too loose.** Our first version only checked that an input was not empty, so nonsense such as `--` was accepted as an event ID. We fixed this by writing a separate `is_valid_...` function for each kind of input and a single `prompt_validated()` loop that keeps asking until the value passes. We learned that validation should be designed around what a correct value looks like, not only around what an empty value looks like, and that centralising it in one reusable function keeps the whole program consistent.

**Challenge 2: saving nested data in a CSV file.** Each event contains several students, each with attendance, but a CSV cell holds only one value. We solved it by packing the nested data into text (`ID|Name|email` separated by `;`) when saving and unpacking it when loading. This created a new problem: a name containing; or | would corrupt the file, so we made the validators reject those characters. We learned that the way data is stored affects the rules for what the user may enter, and that loading code must tolerate bad data (for example, skipping malformed entries instead of crashing).

---

## AI Assistance Disclosure and References

**Tool used:** Claude

**What we asked it to do:**

- Assist with writing the README file
- Highlighting syntax errors and bugs within the python code.
- Assisted in structuring code correctly (Indentation and loops).
- We also used it to insert comments so we could better track the operations taking place in the code

---

## Declaration of Authorship

We declare that this work is our own, that any AI assistance is fully disclosed in this README, and that each of us can explain every part of the submitted code.

| Full Name | ID # | Typed Signature | Date |
|---|---|---|---|
| Chadrick Thompson | 2405303 | C.Thompson | 12/4/2026 |
| Ashanti Powell | 2106636 | A.Powell | 12/4/2026 |
| Sanique Christian | 2401824 | S.Christian | 12/4/2026 |
| Gillian Gordon | 2607024 | G.Gordon | 12/4/2026 |

---

## Member Contribution Report

The table below follows the four-part split used in `project.py`. Replace the member names, and edit any row so it matches who actually did the work.

| Member | Features | Functions | Testing | Documentation |
|---|---|---|---|---|
| **Member1:** Chadrick Thompson | Login, main menu, inventory, input helpers | `prompt_non_empty_string`, `prompt_int`, `prompt_validated`, `prompt_yes_no`, `is_valid_item_code`, `is_valid_item_name`, `is_valid_category`, `login`, `display_menu`, `add_inventory_item`, `select_inventory_item`, `edit_inventory_quantity`, `manage_event_inventory`, `inventory_menu`, `main` | T1-T7, T22, T23 | Sections A and B, F (How to Run), G (Required Libraries) |
| **Member 2:** Sanique Christian | Event management | `is_valid_event_id`, `is_valid_event_name`, `is_valid_event_date`, `create_event`, `print_event_summary`, `view_all_events`, `search_event`, `edit_event`, `delete_event`, `view_event_details`, `manage_events_menu` | T8-T12, T24 | Section C (Problem Statement), Section D (features) |
| **Member 3:** Ashanti Powell | Student registration and attendance | `is_valid_student_id`, `is_valid_full_name`, `is_valid_email`, `register_student`, `manage_attendance` | T13-T19 | Section E (Programming Concepts Used), Section H (Sample Inputs and Outputs) |
| **Member 4:** Gillian Gordon | Saving, loading and reports | `load_data`, `save_data`, `view_reports` | T20, T21, T25, GUI tests G1-G6 | Section I (Testing), Section J (Challenges), Sections K-M |
