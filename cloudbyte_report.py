#!/usr/bin/env python3
"""CloudByte Ops Reporter: summarise CloudByte's activity from the command line."""

import csv
import re

#Reading the CSV file
with open("users.csv") as csv_file:
   dept_of = {row["username"]: row["department"] for row in csv.DictReader(csv_file)}

def get_date(record):
    return record["date"]

def get_user(record):
    return record["user"]

def get_dept(record):
    return dept_of[get_user(record)]

def get_timestamp(record):
    return record["timestamp"]

def get_hours(record):
    return record["hour"]

def get_action(record):
    return record["action"]

def get_path(record):
    return record["path"]

def get_status_code(record):
    return record["status"]

LOG_LINE = r'(?P<date>\d{4}-\d{2}-\d{2})T(?P<timestamp>(?P<hour>\d{2}):(?P<minute>\d{2}):(?P<second>\d{2})) (?P<user>[a-z]+) (?P<action>[a-z]+) "(?P<path>[^"]+)" (?P<status>\d{3})'

def main():
   with open("cloudbyte_access.log") as log_file:
        records = [re.fullmatch(LOG_LINE, line.strip()).groupdict() for line in log_file]

   print("CloudByte Access Report")
   from_date = get_date(records[0])
   from_time = get_timestamp(records[0])
   to_date = get_date(records[-1])
   to_time = get_timestamp(records[-1])
   print(f"{len(records)} events from {from_date} {from_time} to {to_date} {to_time} \n")

   for record in records:
        print(f"{get_date(record)} {get_timestamp(record)} {get_user(record)} {get_action(record)}")

   # 03 From Listing to Counting
   print()
   user_pairs = count_and_rank(records, get_user)
   print("Most active users")
   for rank, (count, name) in enumerate(user_pairs, start=1):
        print(f"  {rank}. {name}: {count} events")

   #04 - Section
   #Busiest Hours
   print()
   hour_pairs = count_and_rank(records, get_hours)
   print("Busiest hours")
   for count, hour in hour_pairs:
      print(f"  {hour}:00  {count} events")

   #Activity By Type
   print()
   user_actions = count_and_rank(records,get_action)
   print("Activity by type")
   for rank, (count, action) in enumerate(user_actions, start=1):
        print(f"  {rank}. {action}: {count} events")

   #Task 2: Most active logins
   print()
   print("Most active logins")
   logins = [ record for record in records if get_action(record) == "login"]
   most_active_login = count_and_rank(logins,get_user)
   for rank, (count, user) in enumerate(most_active_login,start=1):
       print(f"   {rank}. {user}: {count} events")


   #Task 3: Activity for one user
   print()
   user = "alice"
   all_actions_records = [ record for record in records if get_user(record) == user]
   action = count_and_rank(all_actions_records,get_action)
   print(f"Activity for {user}")
   for rank, (count, action) in enumerate(action, start=1):
      print(f"  {rank}. {action}: {count} events")

   #Activity by department
   print()
   dept_pairs = count_and_rank(records, get_dept)
   print("Activity by department")
   for rank, (count, department) in enumerate(dept_pairs, start=1):
      print(f"  {rank}. {department}: {count} events")

   print()
   print("Most requested paths")
   req_pairs = count_and_rank(records, get_path)
   for rank, (count, path) in enumerate(req_pairs, start=1):
      print(f"  {rank}. {path}: {count} requests")

   print()
   print("Failed requests by department")
   fail_req = [record for record in records if get_status_code(record) == "404" or get_status_code(record) == "500" ]
   fail_req_dept = count_and_rank(fail_req, get_dept)
   for rank, (count, department) in enumerate(fail_req_dept, start=1):
    print(f"  {rank}. {department}: {count} failed")

   print()
   print("Failed requests by path")
   fail_req_path = count_and_rank(fail_req, get_path)
   for rank, (count, path) in enumerate(fail_req_path, start=1):
      print(f"  {rank}. {path}: {count} failed")


def count_and_rank(records,get_key):
   counts = {}
   for record in records:
        key = get_key(record)
        counts[key] = counts.get(key, 0) + 1
   pairs = [ (count, key) for key, count in counts.items()]
   pairs.sort(key=by_count_then_name)
   return pairs

def by_count_then_name(pair):
    """Sort key: busiest first, ties broken A-to-Z by name."""
    count, name = pair          # "name" is whatever was ranked: a username or an hour
    return (-count, name)       # busiest first (negated count), ties A->Z by name

if __name__ == "__main__":
    main() 