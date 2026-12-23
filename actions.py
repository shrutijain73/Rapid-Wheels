import json
import time

# The leave register: one entry for each employee
REGISTER = json.load(open("register_start.json", encoding="utf-8"))

def save_register():
    with open("register.json", "w", encoding="utf-8") as f:
        json.dump(REGISTER, f, indent=2)

def reset_register():
    # put the register back to how it was at the start of the day
    start = json.load(open("register_start.json", encoding="utf-8"))
    REGISTER.clear()
    REGISTER.update(start)
    save_register()

# ---------- The checks alone, so they can run before anyone is asked ----------
def check_booking(customer_id, slot_id, confirm=None):
    if customer_id not in REGISTER["customers"]:
        return "Refused: there is no customer with ID " + str(customer_id) + "."

    customer = REGISTER["customers"][customer_id]
    if customer["booked_slot"] != "":
        return "Refused: this customer already has a booked slot."

    if slot_id not in REGISTER["slots"]:
        return "Refused: the selected slot is not available."
    if REGISTER["slots"][slot_id]["places_left"] <= 0 :
        return "Refused: there are no places left in the selected slot."

    if customer["free_services_left"] == 0:
        prompt = f"Advisor approval needed for {customer_id} on {slot_id}."
        if confirm is None:
            return "Needs a person: this customer has no free services left."
        if str(confirm(prompt)).strip().lower() != "yes":
            return "Needs a person: advisor did not approve."
    return ""

def check_cancel(customer_id):
    if customer_id not in REGISTER['customers']:
        return "Refused: there is no customer with ID " + str(customer_id) + "."
    else :
        if REGISTER['customers'][customer_id]['booked_slot'] == "":
            return "Refused: there is no booked slot for this customer."
    return ""

# ---------- The action ----------

def cancel_booking(customer_id):
    problem = check_cancel(customer_id)
    if problem:
        return problem
    person = REGISTER['customers'][customer_id]
    slot = person["booked_slot"]
    REGISTER['slots'][slot]['places_left'] = REGISTER['slots'][slot]['places_left'] + 1
    person["booked_slot"] = ""
    person["free_services_left"] = person["free_services_left"] + 1
    save_register()
    return ("Cancelled the booking for " + person["name"] + ".")

def booking(customer_id, slot, confirm=None):
    problem = check_booking(customer_id, slot, confirm=confirm)
    if problem:
        return problem
    person = REGISTER["customers"][customer_id]
    person["booked_slot"] = slot
    person["free_services_left"] -= 1
    REGISTER["slots"][slot]["places_left"] -= 1
    save_register()
    return "Booked " + slot + " for " + person["name"] + "."
ACTIONS = {"booking": booking , "cancel_booking": cancel_booking}
CHECKS = {"booking": check_booking , "cancel_booking": check_cancel}

# ---------- The record: one line for every action that was asked for ----------
def write_log(customer_id, action, args, answer, result):
    line = [time.strftime("%Y-%m-%d %H:%M"), customer_id, action, args,
            answer, result]
    with open("record.txt", "a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")

# ---------- The waiting list: actions that a person has to approve ----------

def reset_all():
    # the register and the waiting list, back to how the day started
    reset_register()
