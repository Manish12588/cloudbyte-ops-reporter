#!/usr/bin/env python3
"""Summarise CloudByte's access log for the operations team."""

import csv
import re
import argparse
import logging
import sys


#Here adding the argument for logs and user file with verbose
parser = argparse.ArgumentParser(description="Summarise CloudByte's access log for the operations team.")
parser.add_argument("--log", nargs="?", default="cloudbyte_access.log", help="Provide the log file")
parser.add_argument("--roster", nargs="?", default="users.csv", help="Provide the users csv file")
parser.add_argument("--user", default="", help="Provide the user name for which you want to see report")
parser.add_argument("-v", "--verbose", action="store_true", help="Verbose all the logs information")
args = parser.parse_args()

logging.basicConfig(
    level=logging.INFO if args.verbose else logging.WARNING,
    format="%(levelname)s: %(message)s",
)

#Reading the CSV file
with open(args.roster) as csv_file:
   dept_of = {row["username"]: row["department"] for row in csv.DictReader(csv_file)}

def get_date(record):
    """Return the record's date (YYYY-MM-DD)."""
    return record["date"]

def get_user(record):
    """Return the record's username."""
    return record["user"]

def get_dept(record):
    """Return the department of the record's user, from the roster."""
    return dept_of[get_user(record)]

def get_timestamp(record):
    """Return the record's time of day (HH:MM:SS)."""
    return record["timestamp"]

def get_hours(record):
    """Return the record's hour (HH)."""
    return record["hour"]

def get_action(record):
    """Return the record's action, such as login."""
    return record["action"]

def get_path(record):
    """Return the record's requested path."""
    return record["path"]

def get_status_code(record):
    """Return the record's HTTP status code as a string."""
    return record["status"]

def count_and_rank(records,get_key):
   """Count records by get_key and return (count, key) pairs, busiest first."""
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

LOG_LINE = r'(?P<date>\d{4}-\d{2}-\d{2})T(?P<timestamp>(?P<hour>\d{2}):(?P<minute>\d{2}):(?P<second>\d{2})) (?P<user>[a-z]+) (?P<action>[a-z]+) "(?P<path>[^"]+)" (?P<status>\d{3})'


def main():
   """Read the access log and print the access report to stdout."""
   records = []
   with open(args.log) as log_file:
       for line_number, line in enumerate(log_file, start=1):
           match = re.fullmatch(LOG_LINE, line.strip())
           if match is None:
               logging.warning("skipping line %d: %r not a valid log.", line_number, line.strip())
               continue
           records.append(match.groupdict())
   
   logging.info("loaded %d records from %s", len(records), args.log)

   # A log with no valid line leaves nothing to report, and the header below
   # reads records[0]. Say so on stderr and stop, instead of an IndexError.
   if not records:
    logging.error("no valid records in %s; nothing to report", args.log)
    sys.exit(1)      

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
   user = args.user
   if user:
        print()
        all_actions_records = [ record for record in records if get_user(record) == user]
        action = count_and_rank(all_actions_records,get_action)
        print(f"Activity for {user}")
        for rank, (count, action) in enumerate(action, start=1):
            print(f"  {rank}. {action}: {count} events")
   else:
       print()
       logging.info("no --user given; skipping the per-user report")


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



if __name__ == "__main__":
    main() 