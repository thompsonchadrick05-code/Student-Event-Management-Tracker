"""
UTech Student Event & Inventory Management System

The program is split into 4 parts (one per group member):
    PART 1: Foundation, login, main menu, inventory
    PART 2: Event management (create, view, search, edit, delete)
    PART 3: Student registration and attendance
    PART 4: Data persistence (load/save) and reports
"""

# Read and write the CSV data files
import csv
# Check whether the data files exist
import os
# Regular expressions used for input validation
import re
# Used to check that event dates are real dates
from datetime import datetime
# Type hints that describe the data structures
from typing import Any, Dict, Optional

# =====================================================================
# PART 1: FOUNDATION, LOGIN, MENU AND INVENTORY
# =====================================================================

# Names of the files where data is saved
EVENTS_FILE = "events_data.csv"
INVENTORY_FILE = "inventory_data.csv"

# Administrator login details and the attempt limit
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "utech123"
MAX_LOGIN_ATTEMPTS = 3

# The three attendance states every student can have
STATUS_PRESENT = "Present"
STATUS_ABSENT = "Absent"
STATUS_NOT_RECORDED = "Not Recorded"
VALID_STATUSES = [STATUS_PRESENT, STATUS_ABSENT, STATUS_NOT_RECORDED]

# Upper limits so absurd numbers are rejected
MAX_CAPACITY = 5000
MAX_ITEM_QTY = 10000


def prompt_non_empty_string(prompt: str) -> str:
    """Prompt until a non-empty trimmed string is entered."""
    # Repeat until some text is entered
    while True:
        try:
            # Read the input and remove surrounding spaces
            value = input(prompt).strip()
            # Reject blank input
            if not value:
                print("Error: Input cannot be empty. Please try again.")
                continue
            return value
        # Ctrl+C / Ctrl+D: report it and pass the interruption up
        except (EOFError, KeyboardInterrupt):
            print("\nInput interrupted.")
            raise


def prompt_int(prompt: str, min_val: Optional[int] = None, max_val: Optional[int] = None) -> Optional[int]:
    """Prompt until a valid integer within optional bounds is entered."""
    # Keep asking until a valid whole number is entered
    while True:
        try:
            # Read the input as text
            raw = input(prompt).strip()
            # Reject blank input
            if raw == "":
                print("Error: Please enter a valid number (cannot be blank).")
                continue
            # Convert the text to a whole number (fails if not numeric)
            num = int(raw)
            # Enforce the minimum value
            if min_val is not None and num < min_val:
                print(f"Error: Value must be at least {min_val}.")
                continue
            # Enforce the maximum value
            if max_val is not None and num > max_val:
                print(f"Error: Value must be at most {max_val}.")
                continue
            return num
        # The input was not a whole number
        except ValueError:
            print("Error: Invalid integer. Please enter whole numbers only.")
        # Ctrl+C / Ctrl+D: cancel by returning None
        except (EOFError, KeyboardInterrupt):
            print("\nInput interrupted.")
            return None


# ---------- INPUT VALIDATION HELPERS ----------
def prompt_validated(prompt: str, is_valid, error_message: str) -> str:
    """Keep asking until the value passes the is_valid check. Extra spaces are tidied."""
    # Ask repeatedly until the value passes the check
    while True:
        # Read a non-empty answer and tidy extra spaces
        value = " ".join(prompt_non_empty_string(prompt).split())
        # Accept the value only if it passes the validator
        if is_valid(value):
            return value
        print(f"Error: {error_message}")


def is_valid_event_id(text: str) -> bool:
    """2-5 letters followed by 1-5 digits, e.g. EVT101."""
    return re.fullmatch(r"[A-Za-z]{2,5}[0-9]{1,5}", text) is not None


def is_valid_event_name(text: str) -> bool:
    """3-60 characters, letters/numbers/spaces and basic punctuation, at least one letter."""
    return (3 <= len(text) <= 60
            and re.fullmatch(r"[A-Za-z0-9 '&.,()!-]+", text) is not None
            and re.search(r"[A-Za-z]", text) is not None)


def is_valid_event_date(text: str) -> bool:
    """Must be a real calendar date written as YYYY-MM-DD, today or later."""
    # The text must look like YYYY-MM-DD
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None:
        return False
    # Reject impossible dates such as 2026-02-30
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d")
    except ValueError:  # e.g. 2026-02-30
        return False
    # The date cannot be in the past
    return parsed.date() >= datetime.now().date()


def is_valid_student_id(text: str) -> bool:
    """5-10 letters/digits and at least one digit."""
    return re.fullmatch(r"[A-Za-z0-9]{5,10}", text) is not None and re.search(r"[0-9]", text) is not None


def is_valid_full_name(text: str) -> bool:
    """At least two words (first and last name), letters plus . ' - only, max 50 characters."""
    return len(text) <= 50 and re.fullmatch(r"[A-Za-z][A-Za-z.'-]*( [A-Za-z][A-Za-z.'-]*)+", text) is not None


def is_valid_email(text: str) -> bool:
    """Standard-looking email such as name@utech.edu.jm (no spaces, real domain ending)."""
    pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
    return len(text) <= 80 and re.fullmatch(pattern, text) is not None


def is_valid_item_code(text: str) -> bool:
    """2-6 letters followed by 1-4 digits, e.g. MIC01 or TENT02."""
    return re.fullmatch(r"[A-Za-z]{2,6}[0-9]{1,4}", text) is not None


def is_valid_item_name(text: str) -> bool:
    """2-40 characters, letters/numbers/spaces and basic punctuation, at least one letter."""
    return (2 <= len(text) <= 40
            and re.fullmatch(r"[A-Za-z0-9 '&.,()/-]+", text) is not None
            and re.search(r"[A-Za-z]", text) is not None)


def is_valid_category(text: str) -> bool:
    """2-30 characters, letters, spaces, & / - only."""
    return re.fullmatch(r"[A-Za-z][A-Za-z &/-]{1,29}", text) is not None


def prompt_yes_no(prompt: str) -> bool:
    """Only accepts yes/y or no/n."""
    # Repeat until the answer is yes or no
    while True:
        # Read the answer in lowercase
        answer = prompt_non_empty_string(prompt).lower()
        # Yes means confirm
        if answer in ("yes", "y"):
            return True
        # No means decline
        if answer in ("no", "n"):
            return False
        print("Error: Please answer 'yes' or 'no'.")


def login() -> bool:
    """Ask for admin credentials. The user gets a maximum of 3 attempts."""
    # Show the login banner
    print("==============================================")
    print("   UTech Event & Inventory System - Login")
    print("==============================================")
    # Count the failed attempts
    attempts = 0
    # Allow only the maximum number of attempts
    while attempts < MAX_LOGIN_ATTEMPTS:
        # Ask for the username and password
        try:
            username = prompt_non_empty_string("Username: ")
            password = prompt_non_empty_string("Password: ")
        except (EOFError, KeyboardInterrupt):
            return False

        # Correct details: let the administrator in
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            print("Login successful. Welcome, Administrator!")
            return True

        # Wrong details: count the failure and show attempts left
        attempts += 1
        remaining = MAX_LOGIN_ATTEMPTS - attempts
        print(f"Invalid username or password. Attempts left: {remaining}")

    # All attempts used: deny access
    print("Too many failed attempts. Access denied.")
    return False


def display_menu() -> None:
    """Print the main menu options."""
    # Show the title banner
    print("\n==============================================")
    print(" Student Event & Inventory Management System")
    print("==============================================")
    # List the main menu options
    print("1. Manage Events")
    print("2. Register Student")
    print("3. Manage Attendance")
    print("4. Generate Reports")
    print("5. Manage Inventory")
    print("6. Save & Exit")


def add_inventory_item(inventory: Dict[str, Dict[str, Any]]) -> None:
    """Add a new item or restock an existing item in the inventory system."""
    print("\n--- Add / Restock Inventory Item ---")
    # Ask for a valid item code
    item_code = prompt_validated("Enter Item Code (e.g., MIC01, TENT02): ", is_valid_item_code,
                                 "Item code must be 2-6 letters followed by 1-4 digits (e.g., MIC01).").upper()

    # The item already exists, so restock it
    if item_code in inventory:
        # Work out how many more units can be added
        room_left = MAX_ITEM_QTY - inventory[item_code]["total_qty"]
        # Stop if the item is already at the maximum
        if room_left <= 0:
            print(f"Error: '{inventory[item_code]['name']}' is already at the maximum of {MAX_ITEM_QTY} units.")
            return
        # Ask how many units to add
        add_qty = prompt_int(f"Item '{inventory[item_code]['name']}' exists. Enter quantity to add (1-{room_left}): ",
                             min_val=1, max_val=room_left)
        if add_qty is None:
            return
        # Increase both the total and the available stock
        inventory[item_code]["total_qty"] += add_qty
        inventory[item_code]["available_qty"] += add_qty
        print(f"Restocked {add_qty} unit(s) of '{inventory[item_code]['name']}'. "
              f"Available: {inventory[item_code]['available_qty']}/{inventory[item_code]['total_qty']}.")
        return

    # New item: collect its name, category and quantity
    name = prompt_validated("Enter Item Name: ", is_valid_item_name,
                            "Item name must be 2-40 characters, use letters/numbers, and include a letter.")
    category = prompt_validated("Enter Category (e.g., Audio, Seating, Signage): ", is_valid_category,
                                "Category must be 2-30 characters and contain letters only (spaces, & / - allowed).")
    qty = prompt_int(f"Enter Total Quantity (1-{MAX_ITEM_QTY}): ", min_val=1, max_val=MAX_ITEM_QTY)
    if qty is None:
        return

    # Save the new item in the inventory
    inventory[item_code] = {
        "name": name,
        "category": category,
        "total_qty": qty,
        "available_qty": qty,
    }
    print(f"Added item '{name}' ({item_code}) with {qty} unit(s) available.")


def edit_inventory_quantity(inventory: Dict[str, Dict[str, Any]]) -> None:
    """Update the total quantity of an existing inventory item."""

    print("\n--- Edit Inventory Quantity ---")

    if not inventory:
        print("Inventory is empty. Add items first.")
        return

    # Display items and select one
    item_code = select_inventory_item(inventory)

    if item_code is None:
        print("Inventory selection cancelled.")
        return

    item = inventory[item_code]

    # Calculate quantity already allocated to events
    allocated_qty = item["total_qty"] - item["available_qty"]

    print(f"\nSelected Item: {item['name']} ({item_code})")
    print(f"Current Total Quantity: {item['total_qty']}")
    print(f"Currently Allocated: {allocated_qty}")
    print(f"Currently Available: {item['available_qty']}")

    # The new total cannot be less than the allocated quantity
    new_total = prompt_int(
        f"Enter new total quantity (minimum {allocated_qty}, maximum {MAX_ITEM_QTY}): ",
        min_val=allocated_qty,
        max_val=MAX_ITEM_QTY
    )

    if new_total is None:
        print("Quantity update cancelled.")
        return

    # Update total and available quantities
    item["total_qty"] = new_total
    item["available_qty"] = new_total - allocated_qty

    print("\nInventory updated successfully.")
    print(f"Item: {item['name']}")
    print(f"Total Quantity: {item['total_qty']}")
    print(f"Allocated: {allocated_qty}")
    print(f"Available: {item['available_qty']}")


def select_inventory_item(inventory: Dict[str, Dict[str, Any]]) -> Optional[str]:
    """Display inventory and allow the administrator to select an item."""

    if not inventory:
        print("Inventory is empty. Add items first.")
        return None

    # List of codes so the menu numbers match the items
    item_codes = list(inventory.keys())

    print("\n--- Inventory Selection ---")
    # Print the table heading
    print(f"{'No.':<5}{'Code':<12}{'Item Name':<25}{'Available':<10}")
    print("-" * 52)

    # Print one row for each item
    for index, code in enumerate(item_codes, start=1):
        item = inventory[code]
        print(f"{index:<5}{code:<12}{item['name']:<25}"
              f"{item['available_qty']:<10}")

    print("0. Cancel")

    # Ask which item to select (0 cancels)
    choice = prompt_int(
        f"Select item (0-{len(item_codes)}): ",
        min_val=0,
        max_val=len(item_codes)
    )

    if choice is None or choice == 0:
        return None

    # Return the code of the chosen item
    return item_codes[choice - 1]


def manage_event_inventory(events: Dict[str, Dict[str, Any]], inventory: Dict[str, Dict[str, Any]]) -> None:
    """Allocate inventory items to an event or return allocated items back to available stock."""
    print("\n--- Allocate or Return Event Inventory ---")
    # Events and inventory must both exist first
    if not events:
        print("No events available. Create an event first.")
        return
    if not inventory:
        print("Inventory is empty. Add items first.")
        return

    # Ask which event and check that it exists
    event_id = prompt_non_empty_string("Enter Event ID: ").upper()
    if event_id not in events:
        print(f"Error: Event '{event_id}' not found.")
        return

    # Choose between allocating and returning items
    print("1. Allocate item(s) to event")
    print("2. Return allocated item(s) from event")
    action = prompt_int("Select action (1 or 2): ", min_val=1, max_val=2)
    if action is None:
        return

    # Ask for the item and check that it exists
    item_code = prompt_non_empty_string("Enter Item Code: ").upper()
    if item_code not in inventory:
        print(f"Error: Item code '{item_code}' not found in inventory.")
        return

    # Get the event, the item and how many the event already holds
    ev = events[event_id]
    item = inventory[item_code]
    currently_allocated = ev["allocated_items"].get(item_code, 0)

    # Allocate: move stock from the inventory to the event
    if action == 1:
        if item["available_qty"] <= 0:
            print(f"Error: No available stock for '{item['name']}' ({item_code}).")
            return
        qty = prompt_int(f"Enter quantity to allocate (Available: {item['available_qty']}): ",
                         min_val=1, max_val=item["available_qty"])
        if qty is None:
            return
        # Reduce available stock and record it on the event
        item["available_qty"] -= qty
        ev["allocated_items"][item_code] = currently_allocated + qty
        print(f"Allocated {qty} x '{item['name']}' to '{ev['name']}'. "
              f"Remaining available stock: {item['available_qty']}.")
    # Return: move stock from the event back to the inventory
    else:
        if currently_allocated <= 0:
            print(f"Error: '{ev['name']}' has no '{item['name']}' allocated.")
            return
        qty = prompt_int(f"Enter quantity to return (Allocated to event: {currently_allocated}): ",
                         min_val=1, max_val=currently_allocated)
        if qty is None:
            return
        # Remove the entry if nothing is left allocated
        remaining_alloc = currently_allocated - qty
        if remaining_alloc == 0:
            del ev["allocated_items"][item_code]
        else:
            ev["allocated_items"][item_code] = remaining_alloc
        # Put the units back in stock (never above the total)
        item["available_qty"] = min(item["total_qty"], item["available_qty"] + qty)
        print(f"Returned {qty} x '{item['name']}' from '{ev['name']}'. "
              f"Available stock: {item['available_qty']}/{item['total_qty']}.")


def inventory_menu(events: Dict[str, Dict[str, Any]], inventory: Dict[str, Dict[str, Any]]) -> None:
    """Sub-menu that groups the two inventory features together."""
    # Show the sub-menu until the user goes back
    while True:
        print("\n--- Manage Inventory ---")
        print("1. Add / Restock Inventory Item")
        print("2. Allocate / Return Event Inventory")
        print("0. Back to Main Menu")
        # Read the menu choice (0 goes back)
        choice = prompt_int("Select an option (0-2): ", min_val=0, max_val=2)
        if choice is None or choice == 0:
            return
        # Run the chosen feature
        if choice == 1:
            add_inventory_item(inventory)
        else:
            manage_event_inventory(events, inventory)


# =====================================================================
# PART 2: EVENT MANAGEMENT
# =====================================================================

def create_event(events: Dict[str, Dict[str, Any]]) -> None:
    """Create a new student organization event with a registration limit."""
    print("\n--- Create New Event ---")
    # Ask for a valid event ID
    event_id = prompt_validated("Enter Event ID (e.g., EVT101): ", is_valid_event_id,
                                "Event ID must be 2-5 letters followed by 1-5 digits (e.g., EVT101).").upper()
    # Event IDs must be unique
    if event_id in events:
        print(f"Error: Event ID '{event_id}' already exists.")
        return

    # Collect the event name, date and capacity
    name = prompt_validated("Enter Event Name: ", is_valid_event_name,
                            "Event name must be 3-60 characters, use letters/numbers, and include a letter.")
    date_str = prompt_validated("Enter Event Date (YYYY-MM-DD, e.g., 2026-12-10): ", is_valid_event_date,
                                "Enter a real date as YYYY-MM-DD that is today or later.")
    capacity = prompt_int(f"Enter Maximum Registration Limit (1-{MAX_CAPACITY}): ", min_val=1, max_val=MAX_CAPACITY)
    # Cancel if the input was interrupted
    if capacity is None:
        return

    # Store the new event with empty student, attendance and item records
    events[event_id] = {
        "name": name,
        "date": date_str,
        "capacity": capacity,
        "students": {},          # {student_id: {"full_name": ..., "email": ...}}
        "attendance": {},        # {student_id: "Present" / "Absent" / "Not Recorded"}
        "allocated_items": {},
    }
    print(f"Event '{name}' ({event_id}) created with limit {capacity}.")


def print_event_summary(event_id: str, ev: Dict[str, Any]) -> None:
    """Print one event's details on a few lines (used by view and search)."""
    # Count the students registered so far
    registered = len(ev["students"])
    print(f"[{event_id}] {ev['name']}")
    print(f"    Date: {ev['date']}")
    print(f"    Registered: {registered}/{ev['capacity']}")


def view_all_events(events: Dict[str, Dict[str, Any]]) -> None:
    """Display every event."""
    print("\n--- All Events ---")
    # Nothing to show if there are no events
    if not events:
        print("No events recorded.")
        return
    # Print a summary of every event
    for event_id, ev in events.items():
        print_event_summary(event_id, ev)


def search_event(events: Dict[str, Dict[str, Any]]) -> None:
    """Search events by exact ID, or by part of the name or date."""
    print("\n--- Search Event ---")
    if not events:
        print("No events recorded.")
        return

    # Read the search text in lowercase
    term = prompt_non_empty_string("Enter Event ID, name or date to search: ").lower()
    # Tracks whether any event matched
    found = False
    # Match on the exact ID, or part of the name or date
    for event_id, ev in events.items():
        if term == event_id.lower() or term in ev["name"].lower() or term in ev["date"].lower():
            print_event_summary(event_id, ev)
            found = True
    # Tell the user when nothing matched
    if not found:
        print(f"No events found matching '{term}'.")


def edit_event(events: Dict[str, Dict[str, Any]]) -> None:
    """Edit an event's name, date or capacity. Leave blank to keep the current value."""
    print("\n--- Edit Event ---")
    if not events:
        print("No events recorded.")
        return

    # Ask which event to edit
    event_id = prompt_non_empty_string("Enter Event ID to edit: ").upper()
    if event_id not in events:
        print(f"Error: Event '{event_id}' not found.")
        return

    # Show the current details before editing
    ev = events[event_id]
    print("Current details:")
    print_event_summary(event_id, ev)
    print("(Press Enter on any field to keep the current value.)")

    # Blank = keep current value; anything typed must pass the same checks as create_event
    while True:
        new_name = " ".join(input(f"New name [{ev['name']}]: ").split())
        if not new_name:
            break
        if is_valid_event_name(new_name):
            ev["name"] = new_name
            break
        print("Error: Event name must be 3-60 characters, use letters/numbers, and include a letter.")

    # Update the date (blank keeps the current one)
    while True:
        new_date = input(f"New date [{ev['date']}] (YYYY-MM-DD): ").strip()
        if not new_date:
            break
        if is_valid_event_date(new_date):
            ev["date"] = new_date
            break
        print("Error: Enter a real date as YYYY-MM-DD that is today or later.")

    # Capacity cannot drop below the number already registered
    registered = len(ev["students"])
    lowest = max(1, registered)
    while True:
        new_capacity = input(f"New capacity [{ev['capacity']}] ({lowest}-{MAX_CAPACITY}): ").strip()
        if not new_capacity:
            break
        if new_capacity.isdigit() and lowest <= int(new_capacity) <= MAX_CAPACITY:
            ev["capacity"] = int(new_capacity)
            break
        print(f"Error: Capacity must be a whole number from {lowest} to {MAX_CAPACITY} "
              f"({registered} students are already registered).")

    print(f"Event '{event_id}' updated.")


def delete_event(events: Dict[str, Dict[str, Any]], inventory: Dict[str, Dict[str, Any]]) -> None:
    """Delete an event and return its allocated items to inventory."""
    print("\n--- Delete Event ---")
    if not events:
        print("No events recorded.")
        return

    # Ask which event to delete
    event_id = prompt_non_empty_string("Enter Event ID to delete: ").upper()
    if event_id not in events:
        print(f"Error: Event '{event_id}' not found.")
        return

    # Ask for confirmation before deleting
    if not prompt_yes_no(f"Are you sure you want to delete '{events[event_id]['name']}'? (yes/no): "):
        print("Delete cancelled.")
        return

    # Give allocated stock back before the event disappears
    for item_code, qty in events[event_id]["allocated_items"].items():
        if item_code in inventory:
            item = inventory[item_code]
            item["available_qty"] = min(item["total_qty"], item["available_qty"] + qty)

    # Remove the event
    del events[event_id]
    print(f"Event '{event_id}' deleted. Allocated items were returned to inventory.")


def view_event_details(events: Dict[str, Dict[str, Any]], inventory: Dict[str, Dict[str, Any]]) -> None:
    """Display event statistics and the students who attended."""

    print("\n==============================================")
    print("                EVENT DETAILS")
    print("==============================================")

    # Check whether any events exist
    if not events:
        print("No events recorded.")
        return

    # Ask for the event ID
    event_id = prompt_non_empty_string("Enter Event ID: ").upper()

    # Check whether the event exists
    if event_id not in events:
        print(f"Error: Event '{event_id}' not found.")
        return

    # Retrieve the selected event
    ev = events[event_id]

    # Calculate registration and attendance totals
    registered = len(ev["students"])
    capacity = ev["capacity"]
    available_spaces = capacity - registered

    present = 0
    absent = 0
    not_recorded = 0

    # Count each attendance status
    for student_id in ev["students"]:
        status = ev["attendance"].get(student_id, STATUS_NOT_RECORDED)

        if status == STATUS_PRESENT:
            present += 1
        elif status == STATUS_ABSENT:
            absent += 1
        else:
            not_recorded += 1

    # Calculate percentages
    recorded = present + absent

    attendance_rate = (present / recorded * 100) if recorded > 0 else 0
    capacity_utilisation = (registered / capacity * 100) if capacity > 0 else 0

    # Display event information
    print("\n----------------------------------------------")
    print("EVENT INFORMATION")
    print("----------------------------------------------")
    print(f"Event ID: {event_id}")
    print(f"Event Name: {ev['name']}")
    print(f"Event Date: {ev['date']}")

    # Display registration information
    print("\n----------------------------------------------")
    print("REGISTRATION SUMMARY")
    print("----------------------------------------------")
    print(f"Maximum Capacity: {capacity}")
    print(f"Registered Students: {registered}")
    print(f"Available Spaces: {available_spaces}")
    print(f"Capacity Utilisation: {capacity_utilisation:.1f}%")

    # Display attendance information
    print("\n----------------------------------------------")
    print("ATTENDANCE SUMMARY")
    print("----------------------------------------------")
    print(f"Present: {present}")
    print(f"Absent: {absent}")
    print(f"Not Recorded: {not_recorded}")
    print(f"Attendance Rate: {attendance_rate:.1f}%")
    print("(Calculated using students with recorded attendance.)")

    # Display students who attended
    print("\n----------------------------------------------")
    print("STUDENTS WHO ATTENDED")
    print("----------------------------------------------")

    if present == 0:
        print("No students have been marked as present.")
    else:
        for student_id, student_info in ev["students"].items():
            status = ev["attendance"].get(student_id, STATUS_NOT_RECORDED)

            if status == STATUS_PRESENT:
                print(f"\nStudent ID: {student_id}")
                print(f"Name: {student_info['full_name']}")
                print(f"Email: {student_info['email']}")

    # Display students who were absent
    print("\n----------------------------------------------")
    print("STUDENTS WHO WERE ABSENT")
    print("----------------------------------------------")

    if absent == 0:
        print("No students have been marked absent.")
    else:
        for student_id, student_info in ev["students"].items():
            status = ev["attendance"].get(student_id, STATUS_NOT_RECORDED)

            if status == STATUS_ABSENT:
                print(f"\nStudent ID: {student_id}")
                print(f"Name: {student_info['full_name']}")

    # Display inventory allocated to this event
    print("\n----------------------------------------------")
    print("ALLOCATED INVENTORY")
    print("----------------------------------------------")

    allocated_items = ev.get("allocated_items", {})

    if not allocated_items:
        print("No inventory has been allocated to this event.")
    else:
        for item_code, quantity in allocated_items.items():
            if item_code in inventory:
                item_name = inventory[item_code]["name"]
                print(f"\nItem Code: {item_code}")
                print(f"Item Name: {item_name}")
                print(f"Quantity Allocated: {quantity}")
            else:
                print(f"\nItem Code: {item_code}")
                print("Item details could not be found in inventory.")
                print(f"Quantity Allocated: {quantity}")

    print("\n==============================================")


def manage_events_menu(events: Dict[str, Dict[str, Any]], inventory: Dict[str, Dict[str, Any]]) -> None:
    """Sub-menu for all event management features."""
    # Show the event menu until the user goes back
    while True:
        print("\n--- Manage Events ---")
        print("1. Create Event")
        print("2. View All Events")
        print("3. Search Event")
        print("4. Edit Event")
        print("5. Delete Event")
        print("6. View Event Details")
        print("0. Back to Main Menu")

        # Read the menu choice (0 goes back)
        choice = prompt_int("Select an option (0-6): ", min_val=0, max_val=6)

        # Go back, or run the chosen event feature
        if choice is None or choice == 0:
            return
        elif choice == 1:
            create_event(events)
        elif choice == 2:
            view_all_events(events)
        elif choice == 3:
            search_event(events)
        elif choice == 4:
            edit_event(events)
        elif choice == 5:
            delete_event(events, inventory)
        elif choice == 6:
            view_event_details(events, inventory)


# =====================================================================
# PART 3: STUDENT REGISTRATION AND ATTENDANCE
# =====================================================================

def register_student(events: Dict[str, Dict[str, Any]]) -> None:
    """Register a student (ID, full name, email) while monitoring the event's registration limit."""
    print("\n--- Register Student ---")
    # Events must exist before students can register
    if not events:
        print("No events available. Create an event first.")
        return

    # Ask which event and check that it exists
    event_id = prompt_non_empty_string("Enter Event ID: ").upper()
    if event_id not in events:
        print(f"Error: Event '{event_id}' not found.")
        return

    # Compare current registrations with the limit
    ev = events[event_id]
    current_count = len(ev["students"])
    limit = ev["capacity"]

    # Block registration when the event is full
    if current_count >= limit:
        print(f"Registration closed: '{ev['name']}' is at full capacity ({current_count}/{limit}).")
        return

    # Collect and validate the student ID
    student_id = prompt_validated("Enter Student ID (5-10 letters/digits, e.g., 2012345): ", is_valid_student_id,
                                  "Student ID must be 5-10 letters/digits with at least one digit, no spaces or symbols.").upper()
    # Prevent the same student registering twice
    if student_id in ev["students"]:
        print(f"Student '{student_id}' is already registered for '{ev['name']}'.")
        return

    # Collect and validate the name and email
    full_name = prompt_validated("Enter Full Name (first and last name): ", is_valid_full_name,
                                 "Enter first and last name using letters only (. ' - allowed), max 50 characters.")
    email = prompt_validated("Enter Email Address: ", is_valid_email,
                             "Invalid email format (example: name@utech.edu.jm).").lower()

    # Save the student and start attendance as Not Recorded
    ev["students"][student_id] = {"full_name": full_name, "email": email}
    ev["attendance"][student_id] = STATUS_NOT_RECORDED
    # Confirm the registration and show the spaces remaining
    spots_left = limit - len(ev["students"])
    print(f"Registered '{full_name}' ({student_id}) for '{ev['name']}'. Spots remaining: {spots_left}/{limit}.")


def manage_attendance(events: Dict[str, Dict[str, Any]]) -> None:
    """Record Present / Absent / Not Recorded for each registered student."""
    print("\n--- Manage Attendance ---")
    # Events must exist first
    if not events:
        print("No events available.")
        return

    # Ask which event and check that it exists
    event_id = prompt_non_empty_string("Enter Event ID: ").upper()
    if event_id not in events:
        print(f"Error: Event '{event_id}' not found.")
        return

    ev = events[event_id]
    # There is nothing to record without registered students
    if not ev["students"]:
        print(f"No students registered for '{ev['name']}'.")
        return

    # Keep updating attendance until the user finishes
    while True:
        # Build a list of IDs so the numbers on screen map to students
        student_ids = list(ev["students"].keys())
        print(f"\nStudents registered for {ev['name']} ({event_id}):")
        # List each student with their current status
        for idx, sid in enumerate(student_ids, start=1):
            name = ev["students"][sid]["full_name"]
            status = ev["attendance"].get(sid, STATUS_NOT_RECORDED)
            print(f"  {idx}. {name} ({sid}) - {status}")

        # Pick a student (0 finishes)
        choice = prompt_int("Enter student number to update attendance (or 0 to finish): ",
                            min_val=0, max_val=len(student_ids))
        if choice is None or choice == 0:
            return

        # Choose the new status for that student
        selected_id = student_ids[choice - 1]
        print("  1. Present")
        print("  2. Absent")
        print("  3. Not Recorded")
        status_choice = prompt_int("Select status (1-3): ", min_val=1, max_val=3)
        if status_choice is None:
            return

        # Save the new status
        ev["attendance"][selected_id] = VALID_STATUSES[status_choice - 1]
        print(f"Attendance for '{ev['students'][selected_id]['full_name']}' set to "
              f"{VALID_STATUSES[status_choice - 1]}.")


# =====================================================================
# PART 4: DATA PERSISTENCE AND REPORTS
# =====================================================================

def load_data(events_path: str, inventory_path: str) -> tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """Load events and inventory data from CSV files if they exist."""
    # Start with empty dictionaries
    events: Dict[str, Dict[str, Any]] = {}
    inventory: Dict[str, Dict[str, Any]] = {}

    # Load events only if the file exists
    if os.path.exists(events_path):
        # Catch file or format errors while reading
        try:
            with open(events_path, mode="r", newline="", encoding="utf-8") as f:
                # Read each row as a dictionary
                reader = csv.DictReader(f)
                for row in reader:
                    # Get the event ID and skip blank rows
                    eid = (row.get("event_id") or "").strip().upper()
                    if not eid:
                        continue

                    # Students are stored as "ID|Full Name|email;ID|Full Name|email"
                    students: Dict[str, Dict[str, str]] = {}
                    students_raw = (row.get("students") or "").strip()
                    if students_raw:
                        for entry in students_raw.split(";"):
                            parts = entry.split("|")
                            if len(parts) == 3:
                                students[parts[0].strip().upper()] = {
                                    "full_name": parts[1].strip(),
                                    "email": parts[2].strip(),
                                }

                    # Attendance is stored as "ID:Status;ID:Status"
                    attendance: Dict[str, str] = {}
                    attendance_raw = (row.get("attendance") or "").strip()
                    if attendance_raw:
                        for pair in attendance_raw.split(";"):
                            if ":" in pair:
                                sid, status = pair.split(":", 1)
                                sid = sid.strip().upper()
                                status = status.strip()
                                if sid in students and status in VALID_STATUSES:
                                    attendance[sid] = status
                    # Make sure every student has a status
                    for sid in students:
                        attendance.setdefault(sid, STATUS_NOT_RECORDED)

                    # Read allocated items stored as CODE:qty;CODE:qty
                    allocated_raw = (row.get("allocated_items") or "").strip()
                    allocated_items: Dict[str, int] = {}
                    if allocated_raw:
                        for pair in allocated_raw.split(";"):
                            if ":" in pair:
                                item_code, qty_str = pair.split(":", 1)
                                try:
                                    allocated_items[item_code.strip().upper()] = int(qty_str.strip())
                                except ValueError:
                                    continue

                    # Build the event record
                    events[eid] = {
                        "name": (row.get("name") or "Untitled Event").strip(),
                        "date": (row.get("date") or "TBD").strip(),
                        "capacity": max(1, int(row.get("capacity") or 1)),
                        "students": students,
                        "attendance": attendance,
                        "allocated_items": allocated_items,
                    }
        # If loading fails, warn the user and start with no events
        except (OSError, csv.Error, ValueError) as exc:
            print(f"Warning: Could not fully load '{events_path}' ({exc}). Starting fresh for events.")
            events = {}

    # Load inventory only if the file exists
    if os.path.exists(inventory_path):
        try:
            with open(inventory_path, mode="r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Get the item code and skip blank rows
                    code = (row.get("item_code") or "").strip().upper()
                    if not code:
                        continue
                    # Quantities are never negative and available cannot exceed total
                    total_qty = max(0, int(row.get("total_qty") or 0))
                    available_qty = max(0, min(total_qty, int(row.get("available_qty") or total_qty)))
                    # Build the item record
                    inventory[code] = {
                        "name": (row.get("name") or "Unnamed Item").strip(),
                        "category": (row.get("category") or "General").strip(),
                        "total_qty": total_qty,
                        "available_qty": available_qty,
                    }
        # If loading fails, warn the user and start with no inventory
        except (OSError, csv.Error, ValueError) as exc:
            print(f"Warning: Could not fully load '{inventory_path}' ({exc}). Starting fresh for inventory.")
            inventory = {}

    # Hand the loaded data back to the program
    return events, inventory


def save_data(events: Dict[str, Dict[str, Any]], inventory: Dict[str, Dict[str, Any]],
              events_path: str = EVENTS_FILE, inventory_path: str = INVENTORY_FILE) -> None:
    """Persist events and inventory dictionaries to CSV files."""
    # Catch any problem while writing to disk
    try:
        # Write the events file
        with open(events_path, mode="w", newline="", encoding="utf-8") as f:
            # Column headings for the events file
            fieldnames = ["event_id", "name", "date", "capacity", "students", "attendance", "allocated_items"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            # Write one row for each event
            for eid, ev in events.items():
                # Pack students as ID|Name|email and attendance as ID:Status
                students_str = ";".join(
                    f"{sid}|{info['full_name']}|{info['email']}" for sid, info in ev["students"].items()
                )
                attendance_str = ";".join(f"{sid}:{status}" for sid, status in ev["attendance"].items())
                # Pack allocated items as CODE:quantity
                alloc_str = ";".join(f"{k}:{v}" for k, v in ev["allocated_items"].items())
                # Save the event row
                writer.writerow({
                    "event_id": eid,
                    "name": ev["name"],
                    "date": ev["date"],
                    "capacity": ev["capacity"],
                    "students": students_str,
                    "attendance": attendance_str,
                    "allocated_items": alloc_str,
                })

        # Write the inventory file
        with open(inventory_path, mode="w", newline="", encoding="utf-8") as f:
            fieldnames = ["item_code", "name", "category", "total_qty", "available_qty"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            # Write one row for each item
            for code, item in inventory.items():
                writer.writerow({
                    "item_code": code,
                    "name": item["name"],
                    "category": item["category"],
                    "total_qty": item["total_qty"],
                    "available_qty": item["available_qty"],
                })
        # Confirm that saving worked
        print("Data saved successfully.")
    # Report any disk error
    except OSError as exc:
        print(f"Error saving data to disk: {exc}")


def view_reports(events: Dict[str, Dict[str, Any]], inventory: Dict[str, Dict[str, Any]]) -> None:
    """Display summary reports for events, attendance, registration limits, and inventory."""
    print("\n=== EVENTS & ATTENDANCE REPORT ===")
    # Show how many events exist
    print(f"Total events created: {len(events)}")

    # Handle the case where no events exist
    if not events:
        print("No events recorded.")
    else:
        # Report on each event
        for eid, ev in events.items():
            # Registration numbers and free spaces
            registered = len(ev["students"])
            cap = ev["capacity"]
            spaces = cap - registered
            # Count students marked present, absent and not recorded
            present = list(ev["attendance"].values()).count(STATUS_PRESENT)
            absent = list(ev["attendance"].values()).count(STATUS_ABSENT)
            not_recorded = registered - present - absent
            # Attendance % = present / students with a recorded status
            recorded = present + absent
            if recorded > 0:
                attendance_pct = present / recorded * 100
            else:
                attendance_pct = 0.0  # avoids dividing by zero

            # Print the report for this event
            print(f"\n[{eid}] {ev['name']} | Date: {ev['date']}")
            print(f"    Registered: {registered}/{cap} | Available spaces: {spaces}")
            print(f"    Present: {present} | Absent: {absent} | Not Recorded: {not_recorded}")
            print(f"    Attendance percentage: {attendance_pct:.1f}% (of students with a recorded status)")

            # Show the items allocated to this event
            if ev["allocated_items"]:
                alloc_summary = ", ".join(f"{k} (x{v})" for k, v in ev["allocated_items"].items())
                print(f"    Allocated Inventory: {alloc_summary}")
            else:
                print("    Allocated Inventory: None")

    # Inventory report: stock levels and status
    print("\n=== INVENTORY STATUS REPORT ===")
    if not inventory:
        print("No inventory items recorded.")
    else:
        for code, item in inventory.items():
            # OUT OF STOCK at 0, LOW STOCK at 2 or fewer, otherwise OK
            status = "OUT OF STOCK" if item["available_qty"] == 0 else ("LOW STOCK" if item["available_qty"] <= 2 else "OK")
            print(f"[{code}] {item['name']} ({item['category']}) | "
                  f"Available: {item['available_qty']}/{item['total_qty']} | Status: {status}")


# =====================================================================
# MAIN PROGRAM (belongs to PART 1)
# =====================================================================

def main() -> None:
    """Run the main application loop."""
    # Stop the program if login fails
    if not login():
        return

    # Load the saved data from the CSV files
    events, inventory = load_data(EVENTS_FILE, INVENTORY_FILE)

    # Main loop: show the menu until the user exits
    while True:
        display_menu()
        # Read the menu choice
        choice = prompt_int("Select an option (1-6): ", min_val=1, max_val=6)
        # Ask again if the input was interrupted
        if choice is None:
            continue

        # Run the feature the user picked
        if choice == 1:
            manage_events_menu(events, inventory)
        elif choice == 2:
            register_student(events)
        elif choice == 3:
            manage_attendance(events)
        elif choice == 4:
            view_reports(events, inventory)
        elif choice == 5:
            inventory_menu(events, inventory)
        elif choice == 6:
            # Save everything before exiting
            save_data(events, inventory)
            print("Exiting program. Goodbye!")
            break


# Start the program
if __name__ == "__main__":
    main()
