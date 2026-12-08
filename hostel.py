"""
Smart Hostel Room Allocation System
Course : Computational Thinking and Programming (2026CSAE100)

The program gives hostel beds to students according to a priority score.
Data is stored in CSV files:  students.csv, rooms.csv, allocations.csv
Run with:  python hostel.py
"""

import csv
import os

# The data files are always looked for in the same folder as this program,
# even if the program is started by double-clicking or from another folder.
FOLDER = os.path.dirname(os.path.abspath(__file__))
STUDENT_FILE = os.path.join(FOLDER, "students.csv")
ROOM_FILE = os.path.join(FOLDER, "rooms.csv")
ALLOCATION_FILE = os.path.join(FOLDER, "allocations.csv")

STUDENT_FIELDS = ["student_id", "name", "enrollment_no", "year", "outstation",
                  "in_priority_window", "extra_criterion", "preferred_sharing",
                  "application_no", "status"]
ROOM_FIELDS = ["room_no", "capacity"]
ALLOCATION_FIELDS = ["student_id", "name", "score", "room_no", "preference_met"]

# Priority points (change these numbers to change the rules)
POINTS_OUTSTATION = 30
POINTS_FIRST_YEAR = 20
POINTS_IN_WINDOW = 20
POINTS_EXTRA = 30

# Students with these statuses still need a bed
NEEDS_BED = ["pending", "waiting"]


# ---------------------------------------------------------------
# PART 1: reading and writing files
# ---------------------------------------------------------------
def load_csv(filename):
    """Read a CSV file and return a list of dictionaries (one per row)."""
    rows = []
    try:
        file = open(filename, newline="")
        reader = csv.DictReader(file)
        for row in reader:
            rows.append(row)
        file.close()
    except FileNotFoundError:
        pass                      # file does not exist yet -> empty list
    return rows


def save_csv(filename, fieldnames, rows):
    """Write a list of dictionaries to a CSV file."""
    try:
        file = open(filename, "w", newline="")
    except PermissionError:
        print("  ERROR: cannot write", filename)
        print("  Full path:", os.path.abspath(filename))
        print("  Close the file if it is open in Excel, and make sure the folder is not read-only.")
        raise
    writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")  # ignore extra keys like score
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    file.close()


# ---------------------------------------------------------------
# PART 2: taking input safely (keeps asking until the answer is valid)
# ---------------------------------------------------------------
def get_text(message):
    """Ask for text that is not empty."""
    while True:
        value = input(message).strip()
        if value != "":
            return value
        print("  Input cannot be empty.")


def get_yes_no(message):
    """Ask a question and return 'yes' or 'no'."""
    while True:
        answer = input(message + " (yes/no): ").strip().lower()
        if answer == "yes" or answer == "no":
            return answer
        print("  Please type yes or no.")


def get_number(message, allowed):
    """Ask for a number that is in the list 'allowed'."""
    while True:
        try:
            value = int(input(message))
        except ValueError:
            print("  Please enter a number.")
            continue
        if value in allowed:
            return value
        print("  Please choose one of:", allowed)


# ---------------------------------------------------------------
# PART 3: student registration
# ---------------------------------------------------------------
def register_student():
    """Register a new student and save the application."""
    students = load_csv(STUDENT_FILE)

    # A set keeps only unique values, so it is the right container for a membership check
    registered = set()
    for s in students:
        registered.add(s["enrollment_no"])

    enrollment = get_text("Enrollment number: ").upper()
    if enrollment in registered:             # stop duplicate registration
        print("  This student is already registered.")
        return

    name = get_text("Name: ").title()        # cleaning: "meera joshi" -> "Meera Joshi"
    year = get_number("Year of study (1-4): ", [1, 2, 3, 4])
    outstation = get_yes_no("Do you live far from the college (outstation)?")
    window = get_yes_no("Did you apply within the priority window?")
    extra = get_yes_no("Do you meet an additional approved priority criterion?")
    sharing = get_number("Preferred room sharing (2/3/4): ", [2, 3, 4])

    new_student = {
        "student_id": "S" + str(len(students) + 1).zfill(3),
        "name": name,
        "enrollment_no": enrollment,
        "year": str(year),
        "outstation": outstation,
        "in_priority_window": window,
        "extra_criterion": extra,
        "preferred_sharing": str(sharing),
        "application_no": str(len(students) + 1),
        "status": "pending",
    }
    students.append(new_student)
    save_csv(STUDENT_FILE, STUDENT_FIELDS, students)
    print("  Registered", name, "with ID", new_student["student_id"])


def show_students():
    """Show all students."""
    students = load_csv(STUDENT_FILE)
    if len(students) == 0:
        print("  No students registered yet.")
        return
    print("\nID    Name              Enrollment   Year  Pref  Status")
    for s in students:
        print("{:<6}{:<18}{:<13}{:<6}{:<6}{}".format(
            s["student_id"], s["name"], s["enrollment_no"], s["year"],
            s["preferred_sharing"], s["status"]))


# ---------------------------------------------------------------
# PART 4: rooms
# ---------------------------------------------------------------
def count_occupied(rooms, allocations):
    """Return a dictionary: room number -> number of beds already used."""
    occupied = {}
    for room in rooms:
        occupied[room["room_no"]] = 0
    for a in allocations:
        if a["room_no"] in occupied:
            occupied[a["room_no"]] = occupied[a["room_no"]] + 1
    return occupied


def show_rooms():
    """Show every room with occupied and vacant beds."""
    rooms = load_csv(ROOM_FILE)
    allocations = load_csv(ALLOCATION_FILE)
    occupied = count_occupied(rooms, allocations)
    print("\nRoom  Capacity  Occupied  Vacant")
    total_vacant = 0
    for room in rooms:
        capacity = int(room["capacity"])
        used = occupied[room["room_no"]]
        total_vacant = total_vacant + (capacity - used)
        print("{:<6}{:<10}{:<10}{}".format(room["room_no"], capacity, used, capacity - used))
    print("Total vacant beds:", total_vacant)


def add_room():
    """Add a new room (room number must be new)."""
    rooms = load_csv(ROOM_FILE)
    existing_rooms = set()
    for room in rooms:
        existing_rooms.add(room["room_no"])

    room_no = get_text("New room number: ")
    if room_no not in existing_rooms:
        capacity = get_number("Number of beds (2/3/4): ", [2, 3, 4])
        rooms.append({"room_no": room_no, "capacity": str(capacity)})
        save_csv(ROOM_FILE, ROOM_FIELDS, rooms)
        print("  Room", room_no, "added with", capacity, "beds.")
    else:
        print("  This room already exists.")


# ---------------------------------------------------------------
# PART 5: priority score, ranking and allocation  (main logic)
# ---------------------------------------------------------------
def calculate_score(student):
    """Priority score out of 100."""
    score = 0
    if student["outstation"] == "yes":
        score = score + POINTS_OUTSTATION
    if student["year"] == "1":
        score = score + POINTS_FIRST_YEAR
    if student["in_priority_window"] == "yes":
        score = score + POINTS_IN_WINDOW
    if student["extra_criterion"] == "yes":
        score = score + POINTS_EXTRA
    return score


def sort_key(student):
    """Used for sorting: higher score first, then earlier application first."""
    return (-student["score"], int(student["application_no"]))


def rank_students(students):
    """Add a score to every student and return the list sorted by priority."""
    for s in students:
        s["score"] = calculate_score(s)
    return sorted(students, key=sort_key)


def find_room(rooms, occupied, preferred):
    """Find a room with a vacant bed.
    First look for the preferred sharing type, then for any room with space.
    Returns the room dictionary, or None if all beds are full."""
    for room in rooms:
        if int(room["capacity"]) == preferred and occupied[room["room_no"]] < preferred:
            return room
    for room in rooms:
        if occupied[room["room_no"]] < int(room["capacity"]):
            return room
    return None


def run_allocation():
    """Give beds to pending and waiting students, highest priority first."""
    students = load_csv(STUDENT_FILE)
    rooms = load_csv(ROOM_FILE)
    allocations = load_csv(ALLOCATION_FILE)

    # students who still need a bed
    waiting_for_bed = []
    for s in students:
        if s["status"] in NEEDS_BED:
            waiting_for_bed.append(s)
    if len(waiting_for_bed) == 0:
        print("  No students are waiting for a room.")
        return

    occupied = count_occupied(rooms, allocations)
    ranked = rank_students(waiting_for_bed)

    print("\nALLOCATED NOW")
    for s in ranked:
        room = find_room(rooms, occupied, int(s["preferred_sharing"]))
        if room is not None:
            occupied[room["room_no"]] = occupied[room["room_no"]] + 1   # one bed used
            if int(room["capacity"]) == int(s["preferred_sharing"]):
                met = "yes"
            else:
                met = "no"
            allocations.append({"student_id": s["student_id"], "name": s["name"],
                                "score": str(s["score"]), "room_no": room["room_no"],
                                "preference_met": met})
            s["status"] = "allocated"
            note = ""
            if met == "no":
                note = "  (preference not met)"
            print("  {:<16} score {:<4} -> Room {}{}".format(
                s["name"], s["score"], room["room_no"], note))
        else:
            s["status"] = "waiting"

    save_csv(STUDENT_FILE, STUDENT_FIELDS, students)
    save_csv(ALLOCATION_FILE, ALLOCATION_FIELDS, allocations)
    show_waiting_list()


def show_ranking():
    """Show the priority ranking of all students."""
    students = load_csv(STUDENT_FILE)
    if len(students) == 0:
        print("  No students registered yet.")
        return
    ranked = rank_students(students)
    print("\nRank  Name              Score  Status")
    for rank, s in enumerate(ranked, start=1):
        print("{:<6}{:<18}{:<7}{}".format(rank, s["name"], s["score"], s["status"]))


def show_allocations():
    """Show which student has which room."""
    allocations = load_csv(ALLOCATION_FILE)
    if len(allocations) == 0:
        print("  No rooms allocated yet.")
        return
    print("\nName              Score  Room  Preference met")
    for a in allocations:
        print("{:<18}{:<7}{:<6}{}".format(a["name"], a["score"], a["room_no"], a["preference_met"]))


def show_waiting_list():
    """Show students who did not get a bed, best priority first."""
    students = load_csv(STUDENT_FILE)
    waiting = []
    for s in students:
        if s["status"] == "waiting":
            waiting.append(s)
    print("\nWAITING LIST")
    if len(waiting) == 0:
        print("  (empty)")
        return
    for position, s in enumerate(rank_students(waiting), start=1):
        print("  {}. {:<16} score {}".format(position, s["name"], s["score"]))


# ---------------------------------------------------------------
# PART 6: administrator report
# ---------------------------------------------------------------
def show_report():
    """Show summary numbers and a simple bar chart of room occupancy."""
    students = load_csv(STUDENT_FILE)
    rooms = load_csv(ROOM_FILE)
    allocations = load_csv(ALLOCATION_FILE)

    total_beds = 0
    for room in rooms:
        total_beds = total_beds + int(room["capacity"])
    waiting = 0
    pending = 0
    for s in students:
        if s["status"] == "waiting":
            waiting = waiting + 1
        if s["status"] == "pending":
            pending = pending + 1

    print("\n====== ADMINISTRATOR REPORT ======")
    print("Total registered students :", len(students))
    print("Total allocated students  :", len(allocations))
    print("Pending applications      :", pending)
    print("Students on waiting list  :", waiting)
    print("Total beds                :", total_beds)
    print("Vacant beds               :", total_beds - len(allocations))

    # three lists with the same order: room numbers, capacities, beds used
    occupied = count_occupied(rooms, allocations)
    room_numbers = []
    capacities = []
    beds_used = []
    for room in rooms:
        room_numbers.append(room["room_no"])
        capacities.append(int(room["capacity"]))
        beds_used.append(occupied[room["room_no"]])

    print("\nRoom occupancy (# = used bed, . = vacant bed)")
    for room_no, capacity, used in zip(room_numbers, capacities, beds_used):
        vacant = capacity - used
        print("  Room {:<5} [{}{}]  {}/{}".format(
            room_no, "#" * used, "." * vacant, used, capacity))


# ---------------------------------------------------------------
# PART 7: main menu
# ---------------------------------------------------------------
def main():
    while True:
        print("\n===== SMART HOSTEL ROOM ALLOCATION SYSTEM =====")
        print("1. Register student")
        print("2. View all students")
        print("3. View rooms")
        print("4. Add a room")
        print("5. Show priority ranking")
        print("6. Run room allocation")
        print("7. View allocated rooms")
        print("8. View waiting list")
        print("9. Administrator report")
        print("0. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            register_student()
        elif choice == "2":
            show_students()
        elif choice == "3":
            show_rooms()
        elif choice == "4":
            add_room()
        elif choice == "5":
            show_ranking()
        elif choice == "6":
            run_allocation()
        elif choice == "7":
            show_allocations()
        elif choice == "8":
            show_waiting_list()
        elif choice == "9":
            show_report()
        elif choice == "0":
            print("Thank you. Goodbye!")
            break
        else:
            print("  Invalid choice. Please enter a number from 0 to 9.")


try:
    main()
except Exception as error:          # show the problem instead of closing the window
    print("\nSomething went wrong:", error)
    input("Press Enter to close...")