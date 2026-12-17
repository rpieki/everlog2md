import datetime
import json
import pathlib
import re
import subprocess
import sys


## Load Everlog backup .json
result = subprocess.run(["osascript", "-e", 
                         'POSIX path of (choose file of type {"public.json"} with prompt "Please select your Everlog backup .json.")'], 
                        capture_output=True, text=True)

if result.returncode:
    sys.exit(result.stderr)
    
result_path = result.stdout.rstrip("\n")
backup_path = pathlib.Path(result_path)

with backup_path.open("r", encoding="utf-8") as file:
    backup_data = json.load(file)


## Handle json itself; starting by reading existing journals
journals = backup_data['journals']
journal_names = {journal["identifier"]: journal["name"] for journal in journals}

# extract all entries
entries = []
for entry in backup_data["entries"]:
    # handle date
    date = entry['date'] # 2026-05-21T22:20:37Z
    minutes_from_gmt = entry['minutesFromGMT'] # integer
    
    gmt_datetime   = datetime.datetime.fromisoformat(date)
    gmt_offset     = datetime.timedelta(minutes=minutes_from_gmt)
    local_timezone = datetime.timezone(gmt_offset)
    local_datetime = gmt_datetime.astimezone(local_timezone)
    local_date     = local_datetime.date()
    date_str       = local_date.strftime("%B %-d, %Y")
        
    # handle entry text
    content  = entry['content'] # "# title\n\ntext"
    lines    = content.splitlines()
    if lines and lines[0].startswith("#"):
        heading    = lines[0].lstrip("# ")
        start_line = 1
    else:
        heading    = ""
        start_line = 0
    text = "\n".join(lines[start_line:]).lstrip("\n")
    
    # handle journal association
    journal_id   = entry['journal'] # ID to journal
    journal_name = journal_names[journal_id]
    
    # handle coordinates
    if entry.get('latitude') is not None and entry.get('longitude') is not None:
        coords = (entry['latitude'], entry['longitude']) # (float, float)
    else:
        coords = None
        
    # populate dictionary
    entry_data = {
        "heading": heading,
        "text": text,
        "date": local_date,
        "journal": journal_name,
        "coords": coords,
        "date_str": date_str
    }
    
    entries.append(entry_data)


## Export to Markdown
output_path = pathlib.Path(__file__).parent / "output"
output_path.mkdir(exist_ok=True)

for journal_name in journal_names.values():
    (output_path / journal_name).mkdir(exist_ok=True)

for entry in entries:
    # generate filename
    filename = str(entry["date"])
    title    = entry["date_str"]
    heading  = entry["heading"]
    
    if heading:
        # remove symbols and replace whitespace with hyphens
        title += " " + heading
        slug   = re.sub(r'[^\w\s]|_', '', title.lower()).strip()
        slug   = re.sub(r'\s+', '-', slug)
        
        filename += "-" + slug
    
    filename += ".md"
    
    # generate journal entry
    coords = entry["coords"]
    journal_entry = [
        "---",
        f"title: {title}",
        f"date: {entry["date"]}",
        *([f"coords: [{coords[0]}, {coords[1]}]"] if coords is not None else []),
        "---",
        "",
        entry["text"]
    ]
    
    journal_entry = "\n".join(journal_entry)

    # write to disk
    entry_path = output_path / entry["journal"] / filename
    stem       = entry_path.stem
    suffix     = entry_path.suffix
    
    counter = 2
    while entry_path.exists():
        filename   = f"{stem}-{counter}{suffix}"
        entry_path = output_path / entry["journal"] / filename
        counter   += 1
        
    entry_path.write_text(journal_entry, encoding="utf-8")

