# Smart Hostel Room Allocation System

A menu-driven Python program that gives shared hostel beds to students using a
priority score, their room-sharing preference and the number of beds in each room.

**Course:** Computational Thinking and Programming (2026CSAE100), Bennett University
**Team:** Yogita (leader), Ridhima Sharma, Yamini, Riya Singh, Priyal

## Features
- Register students (duplicate check, every answer is validated)
- Priority score out of 100 and ranking (tie: earlier application first)
- Automatic bed allocation that never exceeds room capacity
- Ranked waiting list; new rooms can be added to place waiting students
- Views: students, rooms, ranking, allocated rooms, waiting list
- Administrator report with a simple occupancy bar chart
- Data stored in CSV files

## How to run
Python 3 is needed. No extra libraries.

    python hostel.py

Keep `hostel.py`, `students.csv`, `rooms.csv` and `allocations.csv` in the same folder.
To start again with the sample data, copy the three files from `sample_data/` over them.

## Files
| File | Purpose |
|---|---|
| `hostel.py` | The whole program |
| `students.csv` | Student records and status (pending / allocated / waiting) |
| `rooms.csv` | Room numbers and number of beds |
| `allocations.csv` | Which student has which room |
| `sample_data/` | Fresh copy of the sample data (10 students, 3 rooms) |

## Priority points (demonstration values)
Outstation 30, first year 20, applied within priority window 20, additional approved criterion 30 (maximum 100).
