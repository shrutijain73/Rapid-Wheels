import json
from actions import (REGISTER, reset_register, check_booking, check_cancel,
                     booking, cancel_booking)

# Tests of our own code. No model, no key, about a second.
# Run after every change:  python check_all.py
#
# Every test starts from the same register (reset_register), and returns
# True when the thing that must stay true is true.

START = json.load(open("register_start.json", encoding="utf-8"))

def fresh():
    reset_register()          # put the register back to how the day starts

# ---------- The checks alone ----------
def t_unknown_customer():
    fresh()
    return check_booking("C999", "TUE-PM") != ""

def t_unknown_slot():
    fresh()
    return check_booking("C201", "MON-AM") != ""

def t_no_free_service_needs_person():
    # C203 has 0 free services: a person decides, so the reason must say so
    fresh()
    return check_booking("C203", "WED-AM").startswith("Needs a person")

def t_full_slot_refused():
    # C204 has free services, but TUE-AM has 0 places: refused, not needs_person
    fresh()
    return check_booking("C204", "TUE-AM").startswith("Refused")

def t_second_booking_refused():
    # C205 already has WED-AM
    fresh()
    return check_booking("C205", "TUE-PM") != ""

def t_possible_booking_passes():
    fresh()
    return check_booking("C202", "TUE-PM") == ""

def t_cancel_without_booking_refused():
    fresh()
    return check_cancel("C201") != ""

def t_cancel_unknown_customer_refused():
    fresh()
    return check_cancel("C999") != ""

# ---------- The actions: what really changes ----------
def t_booking_changes_three_things():
    fresh()
    booking("C202", "TUE-PM")
    c = REGISTER["customers"]["C202"]
    s = REGISTER["slots"]["TUE-PM"]
    return (c["free_services_left"] == 1
            and c["booked_slot"] == "TUE-PM"
            and s["places_left"] == 1)

def t_refused_booking_changes_nothing():
    fresh()
    booking("C204", "TUE-AM")          # full slot
    booking("C203", "WED-AM")          # no free service
    booking("C205", "TUE-PM")          # already booked
    return REGISTER == START

def t_cancel_gives_back_three_things():
    fresh()
    cancel_booking("C205")             # C205 starts with WED-AM
    c = REGISTER["customers"]["C205"]
    s = REGISTER["slots"]["WED-AM"]
    return (c["free_services_left"] == 2
            and c["booked_slot"] == ""
            and s["places_left"] == 2)

def t_book_then_cancel_restores_register():
    fresh()
    booking("C202", "TUE-PM")
    cancel_booking("C202")
    return REGISTER == START

TESTS = [
    ["an unknown customer is refused", t_unknown_customer],
    ["an unknown slot is refused", t_unknown_slot],
    ["no free service gives 'Needs a person'", t_no_free_service_needs_person],
    ["a full slot is refused", t_full_slot_refused],
    ["a second booking is refused", t_second_booking_refused],
    ["a possible booking passes the check", t_possible_booking_passes],
    ["cancel with no booking is refused", t_cancel_without_booking_refused],
    ["cancel for an unknown customer is refused", t_cancel_unknown_customer_refused],
    ["a booking changes exactly three things", t_booking_changes_three_things],
    ["a refused booking changes nothing", t_refused_booking_changes_nothing],
    ["a cancel gives back exactly three things", t_cancel_gives_back_three_things],
    ["book then cancel restores the register", t_book_then_cancel_restores_register],
]

passed = 0
for name, test in TESTS:
    try:
        ok = test()
    except Exception as e:             # a crash in our code counts as a fail
        ok = False
        name = name + "  (crashed: " + str(e)[:60] + ")"
    if ok:
        passed = passed + 1
        print("PASS |", name)
    else:
        print("FAIL |", name)

fresh()                                # leave the register clean
print("Code checks:", passed, "of", len(TESTS))