"""
Demonstration of the filter_parkruns() function.

This script demonstrates the inclusion and exclusion
capabilities of the parkrun filtering functions.
"""
from datetime import date

from . import (
    CONFIG,
    ParkrunAnalysis,
    filter_parkruns,
    Countries
)

def print_banner():
    print("=" * 60)

# ---------------------------------------------------------
# 1. Load data
# ---------------------------------------------------------

analysis = ParkrunAnalysis(CONFIG)

df = analysis.get_dataframe()

print_banner()
print("PARKRUN FILTER DEMONSTRATION")
print_banner()
print()

print(f"Total results: {len(df):,}")
print(f"Unique athletes: {df['display_name'].nunique():,}")
print(f"Unique events: {df['event_id'].nunique():,}")
print(f"Countries: {df['country'].nunique():,}")


# ---------------------------------------------------------
# 2. Event filters
# ---------------------------------------------------------

print()
print_banner()
print("EVENT FILTERS")
print_banner()

# Filter by a single event
single_event = ["Coober Pedy Oval"]
results = filter_parkruns(df,
                          events=single_event
)
print(f"Single event ({single_event[0]}): {len(results):,} results")

# Filter by multiple events
multiple_events = ["Carisbrooke", "Mawson Lakes", "Torrens"]
results = filter_parkruns(df,
                          events=multiple_events
)
print(f"Multiple events ({', '.join(multiple_events)}): {len(results):,} results")

# Filter by country
single_country = [Countries.AUSTRALIA]
results = filter_parkruns(df,
                          countries=single_country
)
print(f"{single_country[0].upper()}: {len(results):,} results")

# Filter by multiple countries
multiple_countries = [Countries.NEW_ZEALAND, Countries.USA, Countries.UK]
results = filter_parkruns(df,
                          countries=multiple_countries
)
print(f"Multiple countries ({', '.join(multiple_countries).upper()}): {len(results):,} results")


# ---------------------------------------------------------
# 3. Athlete filters
# ---------------------------------------------------------

print()
print_banner()
print("ATHLETE FILTERS")
print_banner()

# Filter by athlete
athlete = df["display_name"].dropna().iloc[0]

results = filter_parkruns(df,
                          athletes=[athlete]
)
print(f"Individual athlete ({athlete}): {len(results):,} results")

# Filter by multiple athletes
athletes = df["display_name"].dropna().unique()[:3].tolist()

results = filter_parkruns(df,
                          athletes=athletes
)
print(f"Multiple athletes ({', '.join(athletes)}): {len(results):,} results")

# ---------------------------------------------------------
# 4. Date filters
# ---------------------------------------------------------

print()
print_banner()
print("DATE FILTERS")
print_banner()

# Filter between two dates
year = 2024
results = filter_parkruns(df,
                          run_start_date=date(year, 1, 1),
                          run_end_date=date(year, 12, 31)
)
print(f"Results during {year}: {len(results):,}")

# Filter from a particular date onwards
results = filter_parkruns(df,
                          run_start_date=date(year, 1, 1)
)
print(f"Results from {year} onwards: {len(results):,}")

# Filter up to a particular date
results = filter_parkruns(
    df,
    run_end_date=date(year, 12, 31)
)
print(f"Results up to {year}: {len(results):,}")


# ---------------------------------------------------------
# 5. Run number filters
# ---------------------------------------------------------

print()
print_banner()
print("RUN NUMBER FILTERS")
print_banner()

# Events with run numbers between M and N value
min_run_number = 100
max_run_number = 500
results = filter_parkruns(df,
                          min_run_number=min_run_number,
                          max_run_number=max_run_number
)
print(f"Run numbers {min_run_number}-{max_run_number}: {len(results):,}")

# Events with at least N runs
results = filter_parkruns(
    df,
    min_run_number=min_run_number
)
print(f"Run number >= {min_run_number}: {len(results):,}")

# Events with fewer than M runs
results = filter_parkruns(df,
                          max_run_number=max_run_number-1
)
print(f"Run number <= {max_run_number-1}: {len(results):,}")


# ---------------------------------------------------------
# 6. Finishing position filters
# ---------------------------------------------------------

print()
print_banner()
print("POSITION FILTERS")
print_banner()

# Top 10 finishers
top_n = 10
results = filter_parkruns(df,
                          min_position=1,
                          max_position=top_n
)
print(f"Top {top_n} finishers: {len(results):,}")

# Finishers outside the top N
results = filter_parkruns(df,
                          min_position=top_n+1
)
print(f"Position {top_n+1} onwards: {len(results):,}")


# ---------------------------------------------------------
# 7. Finishing time filters
# ---------------------------------------------------------

print()
print_banner()
print("TIME FILTERS")
print_banner()

# Under N minutes
n_minutes = 20.0
results = filter_parkruns(df,
                          max_time=n_minutes
)
print(f"Under {n_minutes} minutes: {len(results):,}")

# Between M and N minutes
min_minutes = 20
max_minutes = 25
results = filter_parkruns(df,
                          min_time=min_minutes,
                          max_time=max_minutes
)
print(f"{min_minutes}-{max_minutes} minutes: {len(results):,}")

# Over N minutes
results = filter_parkruns(df,
                          min_time=max_minutes
)
print(f"{max_minutes} minutes or slower: {len(results):,}")

# ---------------------------------------------------------
# 8. Age grade filters
# ---------------------------------------------------------

print()
print_banner()
print("AGE GRADE FILTERS")
print_banner()

# Age grade above N%
high_age_grade = 0.7
results = filter_parkruns(df,
                          min_age_grade=high_age_grade
)
print(f"Age grade >= {high_age_grade*100}%: {len(results):,}")

# Age grade between 60% and 70%
min_age_grade = 0.6
max_age_grade = 0.7
results = filter_parkruns(df,
                          min_age_grade=min_age_grade,
                          max_age_grade=max_age_grade
)
print(f"Age grade {min_age_grade*100}-{max_age_grade*100}%: {len(results):,}")

# ---------------------------------------------------------
# 9. Personal best filters
# ---------------------------------------------------------

print()
print_banner()
print("PERSONAL BEST FILTERS")
print_banner()

# PB results only
results = filter_parkruns(df,
                          pb=True
)
print(f"Personal bests: {len(results):,}")

# Non-PB results only
results = filter_parkruns(df,
                          pb=False
)
print(f"Non-PBs: {len(results):,}")


# ---------------------------------------------------------
# 10. Exclusion filters
# ---------------------------------------------------------

print()
print_banner()
print("EXCLUSION FILTERS")
print_banner()

# Exclude countries
exclude_countries = [Countries.AUSTRALIA, Countries.NEW_ZEALAND]
results = filter_parkruns(
    df,
    exclude_countries=exclude_countries
)
print(f"Excluding {', '.join(exclude_countries).upper()}: {len(results):,}")

# Exclude events
exclude_events = ["Carisbrooke", "Jubilee Way", "Mawson Lakes", "Stebonheath", "Gawler"]
results = filter_parkruns(df,
                          exclude_events=exclude_events
)
print(f"Excluding selected events ({', '.join(exclude_events)}): {len(results):,}")

# Exclude athletes
results = filter_parkruns(df,
                          exclude_athletes=athletes
)
print(f"Excluding selected athletes ({', '.join(athletes)}): {len(results):,}")

# Exclude a date range
exclude_year = 2025
results = filter_parkruns(df,
                          exclude_run_start_date=date(year, 1, 1),
                          exclude_run_end_date=date(year, 12, 31)
)
print(f"Excluding {exclude_year}: {len(results):,}")

# ---------------------------------------------------------
# 11. Combining filters
# ---------------------------------------------------------

print()
print_banner()
print("COMBINED FILTERS")
print_banner()

# Australian results in 2025
# Excluding selected events
# Only PB results
results = filter_parkruns(df,
                          countries=[Countries.AUSTRALIA],
                          run_start_date=date(2025, 1, 1),
                          run_end_date=date(2025, 12, 31),
                          pb=True,
                          exclude_events=["Carisbrooke"]
)

print(f"Combined filter: {len(results):,} results")


# Age grade above 70%
# At events with at least 100 runs
results = filter_parkruns(df,
                          min_age_grade=0.7,
                          min_run_number=100
)

print(f"High age-grade results and events with 100 runs: {len(results):,}")

# ---------------------------------------------------------
# 12. Display final filtered results
# ---------------------------------------------------------

print()
print_banner()
print("SAMPLE FILTERED RESULTS")
print_banner()

print(
    results[
        [
            "display_name",
            "event_name",
            "run_date",
            "run_number",
            "position",
            "time_seconds",
            "age_grade",
            "pb"
        ]
    ].head(10).to_string(index=False)
)
