# Railway Platform Scheduling System

A simple Python program that decides which platform each train should use.

## Why this project?

A station has many trains but only a few platforms. Two trains cannot use the same platform at the same time. This program takes care of that.

## What can it do?

- Give each train a free platform that is long enough
- Put a train on a waiting list if no platform is free
- Serve waiting express trains first
- Make a new plan when a train is late or cancelled
- Close, reopen or add platforms
- Search for a train and show the full schedule

## How does it work?

1. Enter the number of platforms (up to 24).
2. Enter how many coaches each platform can hold (up to 30).
3. Add a train with its number, timings, coaches and priority (High or Normal).
4. The program tells you its platform, or puts it on the waiting list.

## Example

| Train | Time | What happens |
|---|---|---|
| 12001 | 10:00 to 10:30 | Gets Platform 1 |
| 12002 | 10:15 to 10:45 | Gets Platform 2, because Platform 1 is busy |

This example assumes both platforms are long enough for the trains.

## How to run it

1. Install Python 3.6 or newer.
2. Download this project.
3. Open a terminal in the project folder and type:

```
python source-code/railway_platform_scheduling.py
```

4. Choose options from the menu by typing their number. Type time like 14:30.

## What it cannot do yet

- It does not save your data after you close it.
- A train cannot be scheduled to arrive before midnight and leave after it.
- It has no buttons or screens. You type everything.

## What is inside?

| Folder | Contents |
|---|---|
| source-code | The program |
| presentation | Project slides |
| report | Project report |
