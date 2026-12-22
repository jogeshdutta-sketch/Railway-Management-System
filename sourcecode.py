# Dynamic Railway Platform Scheduling System

# ---------- Classes ----------
class Train:
    def __init__(self, number, arrival, departure, length, priority):
        self.number = number
        self.scheduled = arrival              
        self.arrival = arrival                
        self.departure = departure
        self.length = length
        self.priority = priority              


class Node:                                  
    def __init__(self, train):
        self.train = train
        self.next = None


class Platform:
    def __init__(self, number, max_length):
        self.number = number
        self.max_length = max_length
        self.closed = False
        self.head = None                     

    def trains(self):
        temp = self.head
        while temp:
            yield temp.train
            temp = temp.next

    def find_clash(self, start, end):         
        for t in self.trains():               
            if start < t.departure and end > t.arrival:
                return t
        return None

    def insert(self, train):                  
        new = Node(train)
        if self.head is None or train.arrival < self.head.train.arrival:
            new.next = self.head
            self.head = new
            return
        temp = self.head
        while temp.next and temp.next.train.arrival <= train.arrival:
            temp = temp.next
        new.next = temp.next
        temp.next = new

    def remove(self, train):
        prev = None
        temp = self.head
        while temp:
            if temp.train == train:
                if prev:
                    prev.next = temp.next
                else:
                    self.head = temp.next
                return True
            prev = temp
            temp = temp.next
        return False


platforms = []
trains = {}          # train number -> Train
waiting = []         # waiting queue
conflicts = []       # allocation conflicts


MAX_PLATFORMS = 24
MAX_COACHES = 30


# ---------- Input helpers ----------
def input_number(message):
    while True:
        value = input(message).strip()
        if value.isdecimal() and int(value) > 0:
            return int(value)
        print("Enter a positive whole number.")


def input_limit(message, highest):
    while True:
        value = input_number(f"{message} (1-{highest}): ")
        if value <= highest:
            return value
        print(f"Value cannot be more than {highest}.")


def input_time(message):                      
    while True:
        try:
            h, m = input(message + " (HH:MM): ").split(":")
            h, m = int(h), int(m)
            if 0 <= h <= 23 and 0 <= m <= 59:
                return h * 60 + m
        except ValueError:
            pass
        print("Invalid time. Example: 10:30")


def show_time(minutes):
    day = " (next day)" if minutes >= 1440 else ""
    return f"{minutes // 60 % 24:02d}:{minutes % 60:02d}{day}"


# ---------- Scheduling ----------
def add_waiting(train):
    waiting.append(train)
    # express (High) trains first, then earliest arrival
    waiting.sort(key=lambda t: (t.priority != "High", t.arrival))


def suitable_platforms(train):
    result = [p for p in platforms if not p.closed and train.length <= p.max_length]
    result.sort(key=lambda p: p.max_length)   # smallest suitable platform first
    return result


def allocate(train):
    options = suitable_platforms(train)
    if not options:
        conflicts.append(f"{train.number}: no open platform for {train.length} coaches")
    for p in options:
        other = p.find_clash(train.arrival, train.departure)
        if other is None:
            p.insert(train)
            print(f"{train.number} allotted to Platform {p.number}")
            return
        conflicts.append(f"{train.number}: Platform {p.number} occupied/booked by {other.number} "
                         f"({show_time(other.arrival)} - {show_time(other.departure)})")
    add_waiting(train)
    print(f"{train.number} added to waiting queue")


def add_train():
    number = input("Train number: ").strip().upper()
    if number == "" or number in trains:
        print("Train number is empty or already exists.")
        return
    arrival = input_time("Arrival time")
    departure = input_time("Departure time")
    if departure <= arrival:
        print("Departure must be after arrival (same day).")
        return
    length = input_number("Train length (coaches): ")
    priority = input("Priority (High/Normal): ").strip().capitalize()
    while priority not in ("High", "Normal"):
        priority = input("Type High or Normal: ").strip().capitalize()

    trains[number] = Train(number, arrival, departure, length, priority)
    allocate(trains[number])


def delay_train():
    number = input("Train number: ").strip().upper()
    if number not in trains:
        print("Train not found.")
        return
    train = trains[number]
    now = input_time("Current time")
    if train not in waiting and train.arrival <= now:
        print("Train has already reached the platform. Cannot reschedule.")
        return
    new_arrival = input_time("New arrival time")
    if new_arrival < now or new_arrival < train.scheduled:
        print("New arrival cannot be before the current or scheduled time.")
        return

    # remove old allocation
    if train in waiting:
        waiting.remove(train)
    for p in platforms:
        p.remove(train)

    stay = train.departure - train.arrival
    train.arrival = new_arrival
    train.departure = new_arrival + stay
    allocate(train)
    allocate_waiting(now)
    show_schedule("REVISED SCHEDULE")


def close_platform():
    number = input_number("Platform number to close: ")
    if number > len(platforms):
        print("No such platform.")
        return
    now = input_time("Current time")
    p = platforms[number - 1]
    p.closed = True

    # move only trains whose occupancy has not started
    moved = [t for t in p.trains() if t.arrival > now]
    moved.sort(key=lambda t: (t.priority != "High", t.arrival))
    print(f"Platform {number} closed")
    for t in moved:
        p.remove(t)
        allocate(t)
    allocate_waiting(now)
    show_schedule("REVISED SCHEDULE")


def reopen_platform():
    number = input_number("Platform number to reopen: ")
    if number > len(platforms):
        print("No such platform.")
        return
    platforms[number - 1].closed = False
    print(f"Platform {number} reopened")
    allocate_waiting(input_time("Current time"))
    show_schedule("REVISED SCHEDULE")


def allocate_waiting(now):
    for train in waiting[:]:                  # already in priority order
        stay = train.departure - train.arrival
        best_time = None
        best_platform = None
        for p in suitable_platforms(train):
            earliest = max(train.arrival, now)
            # try requested time, then each time a train leaves
            times = [earliest] + [t.departure for t in p.trains() if t.departure > earliest]
            for start in sorted(times):
                if p.find_clash(start, start + stay) is None:
                    if best_time is None or start < best_time:
                        best_time = start
                        best_platform = p
                    break
        if best_platform:
            train.arrival = best_time
            train.departure = best_time + stay
            best_platform.insert(train)
            waiting.remove(train)
            print(f"{train.number} allotted to Platform {best_platform.number} at {show_time(best_time)}")
        else:
            print(f"{train.number} is still waiting (no suitable platform)")


# ---------- Report ----------
def print_train(t):
    print(f"   {t.number} | {show_time(t.arrival)} - {show_time(t.departure)} | "
          f"{t.length} coaches | {t.priority} | stay {t.departure - t.arrival} min | "
          f"delay {t.arrival - t.scheduled} min")


def show_schedule(title="PLATFORM SCHEDULE"):
    print(f"\n========== {title} ==========")
    for p in platforms:
        status = "CLOSED" if p.closed else "Open"
        print(f"Platform {p.number} (max {p.max_length} coaches) - {status}")
        if p.head is None:
            print("   No trains")
        for t in p.trains():
            print_train(t)

    print("\nWaiting trains:")
    if not waiting:
        print("   None")
    for t in waiting:
        print_train(t)

    print("\nTrain-wise delay and occupancy duration:")
    for t in trains.values():
        print(f"   {t.number} : delay {t.arrival - t.scheduled} min, "
              f"occupancy {t.departure - t.arrival} min")

    print("\nAllocation conflicts:")
    if not conflicts:
        print("   None")
    for c in conflicts:
        print("  ", c)


# ---------- Main program ----------
def add_platforms():
    room = MAX_PLATFORMS - len(platforms)
    if room == 0:
        print("Station is full. No more platforms can be added.")
        return
    for _ in range(input_limit("Number of platforms to add", room)):
        number = len(platforms) + 1
        length = input_limit(f"Coaches Platform {number} can hold", MAX_COACHES)
        platforms.append(Platform(number, length))


def show_platforms():
    print("\nPlatform | Max coaches | Status")
    for p in platforms:
        print(f"{p.number:^8} | {p.max_length:^11} | {'Closed' if p.closed else 'Open'}")


def setup_platforms():
    # clear old data, then take new platform details
    platforms.clear()
    trains.clear()
    waiting.clear()
    conflicts.clear()
    print("\n--- STATION SETUP ---")
    total = input_limit("How many platforms are there in the station?", MAX_PLATFORMS)
    for i in range(1, total + 1):
        length = input_limit(f"How many coaches can Platform {i} hold?", MAX_COACHES)
        platforms.append(Platform(i, length))
    show_platforms()


def search_train():
    number = input("Train number: ").strip().upper()
    if number not in trains:
        print("Train not found.")
        return
    train = trains[number]
    for p in platforms:
        if train in p.trains():
            print(f"{number} : Platform {p.number}")
            break
    else:
        print(f"{number} : in waiting queue")
    print_train(train)


def cancel_train():
    number = input("Train number to cancel: ").strip().upper()
    if number not in trains:
        print("Train not found.")
        return
    now = input_time("Current time")
    train = trains[number]
    if train not in waiting and train.arrival <= now:
        print("Train has already reached the platform. Cannot cancel.")
        return
    if train in waiting:
        waiting.remove(train)
    for p in platforms:
        p.remove(train)
    del trains[number]
    print(f"{number} cancelled")
    allocate_waiting(now)
    show_schedule("REVISED SCHEDULE")


def main():
    print("==========================================")
    print("   RAILWAY PLATFORM SCHEDULING SYSTEM")
    print("==========================================")
    setup_platforms()

    while True:
        print("\n1. Add train")
        print("2. Train arrives late")
        print("3. Close platform")
        print("4. Reopen platform")
        print("5. Allocate waiting trains")
        print("6. Show schedule")
        print("7. Exit")
        print("8. Enter platforms again (clears all trains)")
        print("9. Add more platforms (keeps trains)")
        print("10. Search train")
        print("11. Cancel train")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_train()
        elif choice == "2":
            delay_train()
        elif choice == "3":
            close_platform()
        elif choice == "4":
            reopen_platform()
        elif choice == "5":
            allocate_waiting(input_time("Current time"))
            show_schedule("REVISED SCHEDULE")
        elif choice == "6":
            show_schedule()
        elif choice == "7":
            break
        elif choice == "8":
            setup_platforms()
        elif choice == "9":
            add_platforms()
            if waiting:                       
                allocate_waiting(input_time("Current time"))
                show_schedule("REVISED SCHEDULE")
        elif choice == "10":
            search_train()
        elif choice == "11":
            cancel_train()
        else:
            print("Invalid choice.")


main()