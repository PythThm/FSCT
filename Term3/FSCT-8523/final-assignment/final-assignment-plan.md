# House Keeping
- final assignment, hands-on, individual, late = not accepted
- image: Wes Mantooth.35
- submit as PDF: `lastname_firstname_finalreport.pdf`
- write in Word (doc), convert to PDF at the end
- instructions: `notes/final-assignment-instruction.txt`
- sources for this plan
	- `lecture/DF Reports.pdf` (report structure, rules, template pg.48)
	- `lecture/Forensic Report.docx` (sample report on a fake "W. Mantooth" case, **has deliberate errors**)
	- `lecture/Forensic Artifacts.pdf` (registry hives, prefetch)
	- `lecture/Magnet - Web Artifacts-1.pdf` (IE and Firefox paths)
	- midterm summaries: Advanced Registry, Various Tools 1 + 2, Various Tools 3 + Registry
	- Term 2 FSCT-8513 notes: Axion.md, week 4&5.md (prefetch, timeline, reports)

---
# What the image probably is
- task says `Users/Wes Mantooth/Documents` > `Users` folder means Vista / Win7 or newer
	- XP would be `Documents and Settings` (the sample report uses XP paths, but that case is fake)
- **check the OS version first (task 5), it decides where the IE files are**

---
# Report structure
- basically follow the template in DF Reports pg.48, keep the section numbers
- the assignment tasks go inside section 8 (findings), one subsection each
- order to write it: findings first > analysis > conclusions > executive summary last

## Sections
1. Document control and examiner
	- cover page: report title, case name, version, date, your name, classification (CONFIDENTIAL)
	- document history table (0.1 draft > 1.0 final)
	- "Page X of Y" in the footer
2. Executive summary
	- half a page, plain words, no tool names, no hashes, no paths
	- nothing new here, everything must be in section 8
3. Scope, objectives and questions
	- list the assignment tasks as numbered questions
	- say what is out of scope (ex. unallocated space, other devices)
4. Evidence received
	- table: item 001 = Wes Mantooth.35 image, its hash, size, where you got it, date
5. Acquisition
	- you downloaded the image, you did not image a drive
	- hash the download, write MD5 + SHA-1 in a table
	- (the lab version wanted a fake write blocker story, here just say the image was provided for training)
6. Examination environment and tools
	- table: workstation, OS, every tool **with version number**, time zone setting
7. Methodology
	- steps in order, why you did each one, how you verified it
	- include failures ("tool X could not parse Y, I used Z")
8. Findings (one per task, see below)
9. Analysis, opinions, limitations
	- **"the data shows an account, not a person"**
10. Conclusions
	- one answer per question from section 3, same order, cite finding numbers
11. Glossary
	- hash, registry hive, SID, RID, prefetch, cache, index.dat, places.sqlite, UTC
- Appendices
	- A: hash list .txt (task 4)
	- B: NirSoft / RegRipper exports (CSV or HTML)
	- C: examiner note log summary
	- D: screenshots that are too big for the body

---
# Main tool: Magnet AXIOM
- basically AXIOM does the work, NirSoft + RegRipper are the 2nd tool to verify
- AXIOM Process: builds the case, AXIOM Examine: you look at the results
- ?? menu names below are from my notes + DF Reports slides, check the exact names in your AXIOM version

## Step 0: process the image (do this first)
- Help > About > write the AXIOM version in your notes
- AXIOM Process > create case > case number as the name
	- case file: **not on the OS drive**, enough free space
- add evidence > Computer > Windows > Load evidence > Image > select the Wes Mantooth.35 image
- processing details
	- **turn on hash values (MD5 + SHA-1)**, you need them for task 4
	- keyword list 5 to 10 words (save it for the appendix)
- artifacts: full default Windows profile is fine
- write start time, end time, errors and warnings
- AXIOM computes the image hash > compare with the hash you got from the download > write in notes
- open in AXIOM Examine > bottom left time zone > **set to UTC**

---
# Tasks (section 8 findings)
## 8.1 Export Documents folder (task 2)
- AXIOM Examine > File System view > go to `Users\Wes Mantooth\Documents`
- right-click the folder > save / export it to the desktop (?? check menu name)
- screenshot: the folder in AXIOM File System view + the exported folder on the desktop
- (why AXIOM and not Windows Explorer? AXIOM reads the image directly and shows hidden and system files)

## 8.2 File count, hidden + existing (task 3)
- count in AXIOM File System view first (the item count for the folder)
	- find which ones are hidden: look at the file attributes column in the file details (?? check column name)
- check the total again on the exported copy with PowerShell
	- `Get-ChildItem -Force -Recurse -File | Measure-Object` (`-Force` = include hidden files)
- **warning: the export may not keep the hidden attribute**, so `-Hidden` on the copy can show 0
	- why? because the hidden flag lives in the file system ($MFT), not in the file content
	- so take the hidden count from AXIOM, use PowerShell only for the total
- write: total number, how many hidden, names of hidden files (ex. `desktop.ini` is usually hidden)
- deleted files may also show in AXIOM, say if you counted them or not
- **2 tools, same number = verified**

## 8.3 Hash list in .txt (task 4)
- AXIOM File System view > select the files in the folder > add MD5 / SHA-1 columns > export as CSV > save again as .txt (?? check export steps)
	- hashes only show if you turned on hashing in step 0
- 2nd tool: PowerShell on the exported copy
	- `Get-ChildItem -Force -Recurse -File | Get-FileHash -Algorithm MD5 | Format-List | Out-File hashes.txt`
	- same hash in AXIOM and PowerShell = the export did not change the files
- attach as appendix A, also hash the .txt itself
- **copy hashes from the tool, never type them by hand** (one wrong letter = "not the same file")

## 8.4 OS version + install date (task 5)
- AXIOM Examine > Artifacts > Operating System > Operating System Information (?? check name)
	- shows OS name, version, install date, time zone, computer name
- verify in the raw registry (DF Reports slide 46: "Open SYSTEM and SOFTWARE hives in the registry view")
	- AXIOM File System view > `Windows\System32\config\SOFTWARE` > open it in AXIOM's registry viewer
	- 2nd tool: export the hives (SYSTEM, SOFTWARE, SAM, SECURITY + each `NTUSER.DAT`) > RegRipper
	- `SOFTWARE\Microsoft\Windows NT\CurrentVersion`
	- ProductName, CurrentVersion, CurrentBuild, CSDVersion (service pack), RegisteredOwner
	- InstallDate: Unix epoch number (seconds since 1970-01-01) > decode with DCode > write in UTC
- also get the time zone: `SYSTEM\ControlSet00X\Control\TimeZoneInformation`
	- why? because all the other timestamps depend on it
- screenshot required here
- warning from Advanced Registry lecture: a Windows upgrade can change InstallDate, check against other dates

## 8.5 Users, RID and SID (task 6)
- AXIOM Examine > Artifacts > Operating System > User Accounts
- then check the raw keys in AXIOM's registry viewer
- SAM hive: `SAM\Domains\Account\Users\Names` = user names
	- each user has a hex key (ex. `000003E8` = 1000) = the RID
- full SID: `SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList`
	- each subkey is a SID, `ProfileImagePath` shows which user folder it belongs to
- SID: Security Identifier, full ID of an account (`S-1-5-21-xxxx-xxxx-xxxx-1000`)
- RID: Relative Identifier, the last number of the SID
	- 500 = Administrator, 501 = Guest, 1000+ = accounts someone created
- table: username, RID, SID, last logon, logon count
- verify with RegRipper (samparse plugin) as the 2nd tool
- **an account existing does not mean someone used it** (check logon count)

## 8.6 USB device (task 7)
- AXIOM Examine > Artifacts > Operating System > USB Devices (?? check name)
	- also Amcache > device containers (my Axion.md: "shows hardwares connected at some point")
- then check the raw keys in AXIOM's registry viewer
- SYSTEM hive: `SYSTEM\Select` > "Current" value tells you which ControlSet is active
- `SYSTEM\ControlSet00X\Enum\USBSTOR` > vendor, product, serial number
- also check `SYSTEM\MountedDevices` (drive letter) and `SOFTWARE\Microsoft\Windows Portable Devices\Devices` (friendly name)
- RegRipper usbstor plugin to verify
- write: device name, serial number, first / last connected time (UTC)
- (a serial number with `&` in the 2nd character = Windows made it up, the device has no real serial)

## 8.7 Prefetch (task 8a)
- the task says "export them out" + "use NirSoft and other tools", so AXIOM finds and exports, NirSoft parses
- AXIOM Examine > Artifacts > Operating System > Prefetch Files (AXIOM parses them too, good for checking)
- AXIOM File System view > `Windows\Prefetch` > export the `.pf` files
- WinPrefetchView > Options > Advanced Options > choose the exported folder
- shows: program name, run count, last run time, files it used
- prefetch = **evidence of execution** (the program ran)
- export the list as HTML/CSV for the appendix, put the most interesting rows in the body

## 8.8 IE cache + history (task 8b)
- depends on IE version
	- IE 5 to 9 (XP, Win7): `index.dat` files
		- history: `Users\<user>\AppData\Local\Microsoft\Windows\History\History.IE5\index.dat`
		- cache: `...\Temporary Internet Files\Content.IE5\index.dat`
	- IE 10-11: `Users\<user>\AppData\Local\Microsoft\Windows\WebCache\WebCacheV01.dat` (Web Artifacts pg.86)
- AXIOM Examine > Artifacts > Web Related > Internet Explorer history / cache
	- the artifact details show the source file path > go there in File System view > export the files
- tools: IECacheView (cache), BrowsingHistoryView (history)
- compare record counts: AXIOM vs NirSoft (sample report did this: "312 = 312")
- also TypedURLs in NTUSER.DAT (`Software\Microsoft\Internet Explorer\TypedURLs`) = URLs typed by hand, higher intent
- history vs cache: history = record of visits, cache = downloaded page content

## 8.9 Firefox cache + history (task 8c)
- history: `places.sqlite` in `Users\<user>\AppData\Roaming\Mozilla\Firefox\Profiles\xxxxxxxx.default\`
- cache: in `AppData\Local\...\Profiles\xxxxxxxx.default\cache2\entries`
	- old Firefox versions use a folder called `Cache` instead of `cache2`
	- (Web Artifacts slides say cache2 is in Roaming, but Firefox keeps it in Local, check both)
- AXIOM Examine > Artifacts > Web Related > Firefox Web History, Firefox Web Visits, Firefox Cache
- export the whole profile folder from File System view, also `downloads` and `cookies.sqlite` are useful
- tools: MozillaHistoryView or BrowsingHistoryView (history), MozillaCacheView (cache)
- compare record counts: AXIOM vs NirSoft

## 8.10 Timeline, 2 busy days (task 9)
- AXIOM Examine > Timeline view
- check the time zone is UTC first (bottom left)
- my Axion.md: you can set a time range from date to date, timeline takes time to load
- look at the timeline graph, pick the 2 days with the most user events
- high level only: what kinds of things happened that day
	- ex. "between 14:00 and 17:00 UTC: 42 IE history records, 3 programs run (prefetch), 1 USB connected"
- connect it to findings 8.6 to 8.9, do not add new facts in conclusions

---
# Rules from DF Reports (what the prof marks)
- 6 properties: **reproducible, transparent, objective, complete, clear, controlled**
- first person, past tense for what you did ("I exported"), present tense for evidence ("the file contains")
- **all times in UTC**, say it once at the top of section 8, local time in brackets if needed
- label each timestamp source (registry LastWrite, NTFS, browser database)
- **no "the tool found"** > "I identified, using X, and confirmed by Y"
- verify each finding: open the file, go to the real path, or use a 2nd tool
- every finding has: path, hash if a file, timestamp + zone, note reference, appendix reference
- number tables and figures (Table 8-1, Figure 8-2), caption every screenshot
- paths, hashes, registry keys in monospace font, never split a hash over 2 lines
- no "suspect", "clearly", "proves", "suspicious" > use "the account holder", "is consistent with", "indicates"
- write "the Wes Mantooth account", not "Wes did"

## Keep notes while you work
- **if it's not in the notes, it did not happen**
- each line: date + time + time zone, tool + version, action, result
- ex. `2026-12-08 10:42 PST (UTC-8) - AXIOM Examine [version] - exported Documents to desktop - 37 files`
- this becomes section 7 + appendix C

---
# Mistakes in the sample report (do not copy these)
- the sample report `Forensic Report.docx` has errors on purpose, the prof asked us to find them
- version 1.0 Final but document history stops at 0.2, reviewer "pending"
- executive summary says 3 USB devices, no finding about USB in section 8 (new fact in summary)
- section 4 says chain of custody is in appendix C, it is in appendix B
- Axiom version 8.4 in section 6 but 7.9 in section 7.1
- 7.1 MD5 ends in `...7d`, table 5-1 ends in `...7b`, report says "matched"
- 8.3 "Mr. Mantooth downloaded these files" > opinion + attribution in findings
- table 8-2 "MD5" values look like cut-down SHA-256 values (wrong hash type)
- 8.5 "the user was clearly researching how to take company data" > opinion in findings
- 8.5 table has no time zone label, IE index.dat daily history can store local time ?? check
- 9.1 says warehouse_map.jpg created "two days" before last logon, it is 4 days (03-01 vs 03-05)
- chain of custody row 2 date is 09-12, should be 09-14
- conclusion answers (a) and (b), question (c) pictures has no answer
- **use this list as a checklist before you submit**

---
# Order of work
1. download the image, hash it, start the notes file
2. AXIOM Process: create case, hashing on, process (step 0)
3. AXIOM Examine: tasks 2, 3, 4 (export, count, hash list)
4. AXIOM artifacts + registry viewer: tasks 5, 6, 7 > verify with RegRipper
5. AXIOM export prefetch, IE files, Firefox profile > parse with NirSoft: task 8
6. AXIOM Timeline: task 9
7. write the report: findings > analysis > conclusions > summary
8. check against the mistakes list above > export to PDF > name it right

## Open questions
- ?? how do we get AXIOM: lab PC, VM or student license (none of my notes say)
- ?? does the prof want the hash list in MD5, SHA-1 or both
- ?? the sample report has questions (a)(b)(c) from the lab, the final has 9 tasks, use the tasks as questions
