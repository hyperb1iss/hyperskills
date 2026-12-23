"""Jobs the host runs, by hour of the day (UTC)."""
JOBS = {
    2: ["contacts.backup.run"],
    3: ["contacts.merge.merge_duplicates"],
}
