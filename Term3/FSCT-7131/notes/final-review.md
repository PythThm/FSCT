# House Keeping
- ?? exam date, format and which chapters are on it, not in my files (ask prof)
- this note covers slides ch1 to ch9 in `lecture/` plus the 3 standards PDFs
- slide "ch6" = ch7 in the textbook, ch7 = ch8, ch8 = ch9, ch9 = ch10 (careful when reading the book)
- pg. numbers below are slide numbers, like `ch2 pg.27`

---

# The big picture (read this first)
- basically the whole course is one story
	- risk management > find what can go wrong and how bad it is
	- BIA > if it happens, what hurts the business most
	- contingency plan (CP) > IR, DR, BC plans to react and recover
	- policy > the rules that make everyone follow the plans
- example: a hospital
	- asset is the patient records db
	- threat is ransomware, vulnerability is an unpatched server
	- BIA says records down for 4 hrs = patients at risk, so it is top priority
	- IR plan contains the malware, DR plan restores the server, BC plan moves work to another site if the building is gone
- **order to remember: risk management > BIA > IRP > DRP > BCP**

---

# Ch1 - InfoSec and Risk Management
## Information Security
- InfoSec: protect confidentiality, integrity, availability (CIA) of info
	- in storage, during processing, during transmission (3 states of data)
- CNSS model: CIA triangle grown into a 3D cube (`ch1 pg.5-6`)
	- CNSS - Committee on National Security Systems
	- the 3 sides are CIA x data states x safeguards (policy, education, technology)
- contingency planning is part of InfoSec, cuz it protects availability

## Key terms (`ch1 pg.7-8`)
- Asset: thing we protect, logical (data) or physical (server)
- Threat: anything that could cause loss to an asset (a type, like "hackers")
- Threat agent: one specific case of a threat (a specific hacker group)
- Vulnerability: weakness in the system (unpatched software, weak password)
- Attack: the act of trying to damage an asset, can be on purpose or accident
- Exploit: the technique or tool that uses a vulnerability
- Control / safeguard / countermeasure: thing that stops the attack
- example: ransomware gang (threat agent) uses a phishing email (attack) and a macro bug (exploit) on an unpatched Office (vulnerability) to lock the file server (asset)

## Threat categories (`ch1 pg.10-20`, table 1-2 pg.21)
- trespass: unauthorized access to premises or system
- software attacks: malware
	- virus: needs a host program (macro virus, boot virus)
	- worm: copies itself, no other program needed, fills up resources
	- trojan horse: looks good, is bad (social engineering)
	- back door / trap door: secret access left by the malware payload
	- polymorphism: malware changes its shape to dodge antivirus
	- malware hoax: fake warning emails, waste time
- human error or failure: authorized user, no bad intent
	- error = small mistake, big damage
	- failure = won't or can't follow policy
- theft: physical, electronic, intellectual property (IP)
	- stolen laptop: the data on it matters more than the device
- compromise to IP: trade secrets, copyright, trademark, patent, piracy, exfiltration
- sabotage or vandalism: website defacement, cyberterrorism
- technical software failure: hidden bugs (check Bugtraq, NVD)
- technical hardware failure: device with a flaw, can be intermittent
- forces of nature (force majeure): fire, flood, quake, little warning
- deviations in quality of service: ISP or power goes down
- technological obsolescence: old systems become unreliable
- information extortion: steal data, ask for money (ransomware, card theft)

## Risk Management
- Risk management: find vulnerabilities, then take reasoned steps to protect CIA
- 2 parts
	- risk identification: find and document assets, threats, vulnerabilities
	- risk control: apply controls to reduce the risk
- Sun Tzu quote (`ch1 pg.24`)
	- know yourself = know your assets and controls
	- know the enemy = know your threats
- risk identification steps (`ch1 pg.27-28`)
	- identify, classify and prioritize assets > identify threats > find vulnerabilities > assess controls

## Asset valuation (`ch1 pg.29-32`)
- questions to rank assets
	- most critical to business? most revenue? most profit?
	- most expensive to replace or protect?
	- most embarrassing if leaked? does the law say protect it?
- weighted factor analysis
	- each criterion gets a weight (1 to 100)
	- each asset gets a score per criterion (0.1 to 1.0)
	- score x weight, add them up, highest total = most important asset
	- example table on `ch1 pg.32`

## Data classification (`ch1 pg.33-34`)
- military: public > for official use only > confidential > secret > top secret
- business example: public > for official use > sensitive > classified
- security clearance: people get access on a need-to-know basis

## Threat and vulnerability identification
- threat assessment questions (`ch1 pg.35`)
	- which threats are dangerous here? which are the most dangerous?
	- which cost most to recover from? which cost most to prevent?
- vulnerability id: for each asset, list each threat and how it could happen
	- one threat can have many vulnerabilities
	- use people with different backgrounds

## Risk assessment and the risk formula (`ch1 pg.37-39`)
- Likelihood: chance that a vulnerability gets attacked successfully
- **Risk = (likelihood x value) - % already controlled + uncertainty**
	- the slide lost the minus sign in the PDF text, this is the textbook version
	- example: value 50, likelihood 1.0, 50% controlled, 10% uncertainty
		- 50 x 1.0 = 50
		- minus 50% of 50 = 25
		- plus 10% of 50 = 5
		- risk = 50 - 25 + 5 = 30
- Residual risk: risk that is left after the control is applied
- qualitative risk management: use categories (high, med, low), not numbers
- FAIR - Factor Analysis of Information Risk

## Risk control strategies (`ch1 pg.41-45`), 5 of them
- Defense: stop the attack (preferred)
	- by policy, by training, by technology
- Transference: shift risk to someone else
	- insurance, outsourcing, service contracts
- Mitigation: reduce the damage when it happens
	- this is where contingency planning lives (BIA, IRP, DRP, BCP)
- Acceptance: do nothing, live with it
	- only ok after you did a full cost-benefit analysis and decided protection costs more than the asset
- Termination: remove the asset or stop the activity
	- vs acceptance: you get rid of the risky thing, not just ignore it
- **acceptance is NOT "we forgot", it needs a documented cost-benefit decision**
- (summary slide pg.68 says "avoidance" = defense, same thing)

## Contingency planning (`ch1 pg.46-54`)
- CP: plan to anticipate, react to and recover from bad events
- 4 parts
	- BIA - Business Impact Analysis: what is the impact of each attack, which business functions matter most
	- IRP - Incident Response Plan: identify, classify, respond, recover from an incident
	- DRP - Disaster Recovery Plan: recover at the **primary site** after a disaster
	- BCP - Business Continuity Plan: keep critical functions running at an **alternate site**
- BRP - Business Resumption Plan: DRP + BCP merged into one
- timeline (`ch1 pg.51-53`)
	- IRP first, immediate response
	- if it gets too big > DRP
	- if the main site can't be used for a long time > BCP runs at the same time as DRP
- **IR vs DR vs BC: IR = handle the incident, DR = fix the home site, BC = work somewhere else meanwhile**
- NIST SP 800-34 Rev. 1: 7 steps of CP (`ch1 pg.54`)
	- policy statement > BIA > preventive controls > recovery strategies > develop plan > test, train, exercise > maintain plan

## Policy (`ch1 pg.55-66`)
- Policy: rules from senior management, "organizational law", with penalties
- Standard: detailed "what must be done" to follow a policy
	- de facto = informal, everyone just does it
	- de jure = formal, written and approved
- mission = purpose, vision = goals, strategic planning = moving toward the vision
- 3 types of InfoSec policy
	- EISP - Enterprise InfoSec Policy: top level, sets direction, scope, tone, supports the mission
	- ISSP - Issue-Specific Security Policy: one tech area (email, internet, BYOD)
		- 3 ways to write: separate docs, one big doc, modular doc
		- sections: statement of policy, authorized use, prohibited use, systems management, violations, review, limits of liability
	- SysSP - Systems-Specific Policy: config for one system
		- ACL (access control list): who can do what on which system
		- configuration rules: specific settings in firewall, IDS etc
- policy must not break the law and must stand up in court
- managing policy: owner, review schedule, way to suggest changes, revision date, maybe a sunset (expiry) date

---

# Ch2 - Planning for Organizational Readiness
## CPMT - Contingency Planning Management Team
- the team that runs the whole CP process
- jobs: get management support, write the master CP doc, do the BIA, organize the IR, DR, BC and crisis management sub-teams
- members: champion (senior exec who backs it), project manager, business, IT and InfoSec managers, reps from sub-teams
- **without senior management commitment the CP fails, cuz nobody gives time or money**

## 3 communities of interest (`ch2 pg.8-11`)
- InfoSec people: focus on integrity and confidentiality, sometimes forget availability
- IT people: focus on cost, ease of use, speed
- general management: HR, legal, accounting, the users of the systems

## 4 elements to start CP (`ch2 pg.12`)
- planning methodology
- policy environment
- understanding of causes and effects (BIA)
- money and resources (budget)

## CP policy sections (`ch2 pg.16-17`)
- intro statement, scope and purpose, call for risk assessment and BIA
- major CP components, recovery options, regular testing
- key regulations and standards, key people
- document every CP meeting

## BIA - Business Impact Analysis
- BIA: assess the impact of events and rank the critical business functions
- vs risk management: risk mgmt asks "how do we stop it?", BIA asks **"if the attack succeeds, what do we do next?"**
- starts with the prioritized threat and vulnerability list from risk management
- 5 keys to BIA success (`ch2 pg.19`)
	- set the scope carefully
	- start data gathering
	- find what senior managers need
	- seek objective data, not opinions
	- get the results validated by the process owners
- 3 stages of BIA (NIST)
	1. determine mission/business processes and recovery criticality
	2. identify resource requirements
	3. identify system resource recovery priorities

## Stage 1 weighted analysis (`ch2 pg.22-23`)
- pick categories, give weights that add up to 1.0 (100%)
- score each business function 1 to 10 per category
- weight x score, add up = function's value
- note: weights here add to 1, scores 1 to 10 (ch1 asset table used weights 1 to 100, scores 0.1 to 1.0, don't mix them up)

## Downtime metrics (`ch2 pg.26-32`) **very likely on exam**
- MTD - Maximum Tolerable Downtime: longest the business can live without the function
- RTO - Recovery Time Objective: time to get the **systems** back up
- WRT - Work Recovery Time: time to get the **work** going again after systems are back (restore lost data, enter backlog)
- RPO - Recovery Point Objective: how much **data** you can lose, set by the backup schedule
- **MTD = RTO + WRT**
- example: MTD 3 days > RTO day 1 (fix servers) > WRT days 2 to 3 (reload data, catch up)
- RPO example: weekly backup on Saturday night, system dies Saturday afternoon > lose a whole week > RPO = 1 week
- RTO must be shorter than MTD
- lower RTO = faster failover, lower RPO = more frequent or real-time replication
- both cost more money > cost balance point (`ch2 pg.33`): where cost of downtime meets cost of recovery

## Stage 2 and 3
- identify resource requirements: what hardware, software, people each process needs
- system resource recovery priorities: rank them, primary/secondary/tertiary or critical/very important/important/routine

## BIA data collection methods (`ch2 pg.38-55`)
- online questionnaires
- facilitated data-gathering sessions (focus groups), stop managers from taking over
- process flows and interdependency studies (UML, use case diagrams)
- risk assessment research
- IT application or system logs (failed logins, scans, malware)
- financial reports and budgets
- audit documentation
- production schedules
- **undated info is often worse than no info**

## Budgeting (`ch2 pg.56-61`)
- IR: usually part of normal IT budget (UPS, antivirus, RAID, NAS/SAN)
	- rule of three: online production system, online or near-online backup, offline test/dev system
- DR: **number one expense is insurance**
	- bigger deductible = lower premium, save money for the deductible
- BC: **largest budget overall** (hot site SLAs, "war chest" of cash and credit cards)
- crisis management: main cost is paying employees who can't come to work, plus counseling, funeral costs

---

# Ch3a - System Reliability
## Basic terms
- fault avoidance: prevent bugs during development
- fault tolerance: system keeps working even if a hidden bug fires
- fault forecasting: estimate how many faults and failures will happen
- fault removal: find and fix faults by testing or inspection
- Fault (bug): defect in the code, static
- Failure: when the program does not do what it should, only at runtime
- one fault can cause many failures
- reliability: chance that the system works without failure for a set time
- system reliability = hardware + software + operator reliability

## Reliability Block Diagram (RBD) (`ch3a pg.8-12`)
- picture of how parts connect for reliability
- Series (AND): **all** parts must work, one fails = system fails
	- R = r1 x r2 x ... x rn
	- more parts in series = reliability drops fast
	- example 9.2: 0.95 x 0.87 x 0.82 x 0.73 = **0.4947**
- Parallel (OR): redundant, system fails only if **all** fail
	- R = 1 - (1-r1)(1-r2)...(1-rn)
	- more parts = reliability goes up
	- example 9.3: 1 - (0.05 x 0.13 x 0.18 x 0.27) = **0.9996**
- k-out-of-n: at least k of n parts must work
	- k = n is series, k = 1 is parallel
	- example 9.1: 4 engines, need 2, each R0 = 0.99
		- R = 1 - P(0 work) - P(1 works)
		- = 1 - 0.01^4 - 4 x 0.99 x 0.01^3
		- = **0.999996** (I did this one, it's not on the slide, check with prof ??)

## Availability (`ch3a pg.14-21`)
- Availability: % of scheduled uptime the system is actually up
	- A = uptime / (uptime + downtime)
- MTTF - Mean Time To Failure: avg time until it breaks
- MTTR - Mean Time To Recover (repair): avg time to fix
- MTBF - Mean Time Between Failures
- **MTBF = MTTF + MTTR**
- **A = MTTF / (MTTF + MTTR) = MTTF / MTBF**
- U (unavailability) = MTTR / MTBF, about MTTR / MTTF
- failure rate λ = 1/MTTF, repair rate μ = 1/MTTR
- availability classes (`ch3a pg.15`): learn a few
	- 99% = 3.65 days down a year (managed)
	- 99.9% = 8.76 hrs (well-managed)
	- 99.99% = 52.6 min (fault-tolerant)
	- 99.999% "five nines" = 5.3 min (highly available)
- worked examples (I did the math, check with prof ??)
	- 9.4: need 99%, downtime 6 min > MTBF = 6/0.01 = 600 min > MTTF = 594 min, about 1 failure per 10 hrs
	- 9.5: app server reboots every 20 days (28,800 min), 10 min to reboot
		- A = 28800 / 28810 = 0.99965
		- db down 1 min every 4 hrs (240 min) > A = 240/241 = 0.99585
		- whole site = series > 0.99965 x 0.99585 = **0.9955**
	- 9.6: failure rate 0.15% per 1000 hrs > λ = 0.0000015/hr > MTTF = 1/λ = **666,667 hrs**
	- 9.7: 1.6 outages per system per year > mean time to outage = 8760/1.6 = **5475 hrs**
		- 2.3 hrs down per system per year > A = (8760 - 2.3)/8760 = **99.97%**
- reliability vs availability
	- reliability = how often it fails
	- availability = how often + how long it stays down, more customer focused
	- **high reliability is needed for high availability, but it is not enough** (also need fast repair, backups, clustering)

---

# Ch3b - Contingency Strategies for IR/DR/BC
## 5 procedural mechanisms (`ch3b pg.7`)
- delayed protection, real-time protection, server recovery, application recovery, site recovery

## Backups
- backup = snapshot for recovery, archive = long-term storage for legal reasons
- policy: critical data daily, nonessential weekly, keep at least one copy off-site
- types (`ch3b pg.15`)
	- Full: everything
	- Differential: everything changed since the last **full** backup
	- Incremental: only what changed since the **last backup of any kind**, smallest and fastest
	- Copy: chosen files only
	- Daily: files changed that day
- **restore: differential = full + last diff, incremental = full + every incremental in order**
- disk to disk to tape, disk to disk to cloud (`ch3b pg.12-14`)
- cloud: SaaS, PaaS, IaaS; public, community, private
- tape rotation
	- six-tape rotation
	- Grandfather/Father/Son (slide says grandparent/parent/child): 4 weekly fulls + 1 monthly full

## RAID (`ch3b pg.18-26`)
- RAID - Redundant Array of Independent Disks, still need off-site backup cuz RAID doesn't protect against fire
- RAID 0: striping, no redundancy, one disk dies = all lost
- RAID 1: mirroring (same controller) or duplexing (own controller each)
- RAID 2: Hamming code, not used
- RAID 3: byte striping + dedicated parity disk
- RAID 4: block striping + dedicated parity disk
- RAID 5: block striping, parity spread on all disks, hot swappable, survives 1 disk fail
- RAID 6: like RAID 5 but **double** parity, survives 2 disk fails
- RAID 0+1: stripe then mirror, RAID 1+0 (10): mirror then stripe
- slide mistake: `ch3b pg.25` says RAID 6 is a "combination of RAID 1 and RAID 5", this is wrong, RAID 6 has no mirroring, it is RAID 5 with a second parity block. The next bullet on the same slide (double-distributed parity) is the right one

## Real-time protection and off-site transfer
- mirroring: real-time copy (RAID 1, can be on another system)
- hot server (live), warm server (standby), cold server (test platform)
- bare metal recovery: rebuild the OS from a boot disk and a known good image
- Electronic vaulting: bulk copy in **batches** to off-site
- Remote journaling: send **live transactions** off-site, near real time
- Database shadowing: e-vaulting + remote journaling, writes db copies to 2 places at once
- **e-vaulting = batches, remote journaling = transactions, shadowing = both**
- NAS (network share, cheap, general use) vs SAN (fibre channel, fast, more secure)
- virtualization: easy snapshots, restore whole VM on new host

## Site resumption strategies (`ch3b pg.48-56`)
- exclusive use
	- Hot site: fully ready, can switch in minutes, most expensive
		- ultimate = mirrored site
	- Warm site: hardware but no apps installed, hours to days
	- Cold site: empty room with power and AC only, cheapest, slowest
	- mobile sites, stored equipment, prefab buildings
- shared use
	- time-share: share a site with a partner, risk both need it at the same time
	- service bureau: pay an agency for space when needed, expensive
	- mutual agreement: 2 orgs help each other, written in an MOA (memorandum of agreement)
- **hot = fast + $$$, cold = slow + cheap**

## Service agreements (SLA) (`ch3b pg.57-63`)
- contract that guarantees minimum service from a vendor
- parts: parties, services provided, fees ("2/10 net 30"), indemnification, NDA and IP, non-compete
- if a service isn't written in the SLA, the vendor doesn't have to do it

---

# Ch4 - IR Planning
## IR basics
- IR phases (NIST): preparation > detection and analysis > containment, eradication and recovery > post-incident activity
- IR planning stages (`ch4 pg.6`)
	- form IR planning committee > IR policy > integrate BIA > preventive controls > organize CSIRT > strategies > IR plan > test, train, maintain
- stakeholders: management, IT, InfoSec, legal, HR, PR, users, partners
- champion: CIO or VP of IT
- **first deliverable of the IRP team is the IR policy**

## CSIRT - Computer Security Incident Response Team
- team that prevents, detects, reacts to and recovers from incidents
- CISO creates the IR plan and picks CSIRT members
- alert roster: contact list for an incident

## Incident definition (`ch4 pg.19`)
- an InfoSec incident must have all 3
	- aimed at the org's info assets
	- has a realistic chance of success
	- threatens CIA
- IR is reactive, not a preventive control

## IR plan = 3 sets of procedures
- planning starts with the middle: **during** (most important)
	- trigger: what starts the plan (help desk call, IDS alert, weird logs, outage)
	- IR duty officer: CSIRT member on watch, decides if the plan starts
	- reaction force: team for that scenario, includes a scribe who keeps the event log
	- malware example: verify > quarantine (disconnect) > look for spread > disinfect
- **after**: restore data, scrub systems, forensics, AAR (after-action review)
- **before**: preventive measures, training, testing, rehearsal

## IR plan testing (`ch4 pg.35-38`), from easy to hard
- Desk check: one person reads the plan
- Structured walk-through: team talks through the steps (chalk talk)
- Simulation: each person acts out their task, no real physical actions
- Parallel testing: do the real steps but don't stop normal business
- Full interruption: really do everything, after hours, most risky
- War gaming: attack vs defense exercise (capture the flag)
- **minimum test = periodic walk-through**

## Training
- SETA - Security Education, Training and Awareness
- teach users: how to spot an attack, how and who to report to, patch, no shady attachments
- general vs managerial (want personal training, resist) vs technical users (more detail)

## Final IR plan (`ch4 pg.48-50`)
- test semiannually
- physical copy: unique colored binder with reflective tape, index, store secure but easy to reach

---

# Ch5 - Detection and Decision Making
## Terms
- Event: anything you can observe
- Adverse event: event with bad results
- Incident: adverse event that becomes a real threat to operations
- incident candidate: possible incident, not confirmed
- NIST categories: DoS, malicious code, unauthorized access, inappropriate usage, multiple component
- Precursor: sign an incident **might** happen in the future (port scan)
- Indication: sign an adverse event is **happening now**

## Pipkin's 3 indicator levels (`ch5 pg.7-11`) **likely on exam**
- Possible
	- unfamiliar files, unknown processes, weird CPU or disk use, strange crashes
- Probable
	- activity at odd times, new unknown accounts, reported attacks, IDPS alert
- Definite (activate IR plan)
	- dormant account used, logs changed, hacker tools found, partner or hacker tells you
	- loss of CIA, policy or law broken
- example: an account of an employee who left 6 months ago logs in at 3am > dormant account = definite

## False positives and noise
- most alerts are false positives
- False positive: alarm but no attack
- False negative: real attack, no alarm (worse)
- Noise: legit activity wrongly flagged
- Tuning: adjust the IDPS to cut both false positives and false negatives

## IDPS - Intrusion Detection and Prevention System
- IDS: detects and alarms, IPS: detects and actively blocks
- terms: alarm clustering/compaction, alarm filtering, confidence value, evasion, site policy, true/false attack stimulus (`ch5 pg.16-19`)
- why use one: deterrent, catch what other controls miss, document threats, quality control, forensic data
- placement types
	- NIDPS (network): watches a segment
		- inline sensor (traffic goes through it) vs passive sensor (SPAN or mirror port, off to the side)
		- signature matching, protocol verification, Snort
		- wireless NIDPS: rogue APs, MITM
	- HIDPS (host): on one machine, "system integrity verifier"
		- watches key files, alerts on create, modify, delete
		- can see encrypted data, independent audit trail
		- files ranked red/yellow/green
	- AppIDPS (application): watches users and an app, traces actions to a user
- detection methods
	- Signature-based (knowledge-based): matches known patterns, must keep updating, misses new attacks
	- Anomaly-based (behavior-based): compares to a baseline, clipping level, catches new attacks but more false positives
	- LFM - Log File Monitor: reviews logs from many systems
- **signature = known attacks only, anomaly = can catch zero-days but noisy**

## Automated response (`ch5 pg.45-48`)
- trap and trace: find the source, but don't "back hack" (illegal)
- honeypot: fake server to attract attackers, production vs research
- honeynet: network of honeypots
	- inbound connection = probe or attack, outbound = honeynet got compromised
- honeytoken: fake record with no real use, any access = alarm
- legal risk: enticement (ok) vs entrapment (not ok)

## Decision making and data collection
- NIST tips: profile networks, know normal, central logging, **sync all clocks**, event correlation, knowledge base
- logs: must be enabled first, protected, rotated, archived
- HIDPS: compare file hashes against a known good copy
- check for unauthorized hardware, physical signs of entry
- **understanding normal is how you spot abnormal**

---

# Ch6 - Response Strategies (textbook ch7)
## Philosophy
- protect and forget: fix it, move on, focus on business
- apprehend and prosecute: collect evidence to go after the attacker, needs forensics and chain of custody
- first step when CSIRT arrives: **assess the situation**, then regain control

## Containment > eradication > recovery
- containment options (`ch6 pg.7-8`)
	- monitor, disable access to shared systems, change passwords or disable accounts
	- disable services, disconnect from network, shut down
	- check redundant systems weren't hit too
- identify attacker: verify IP, web research, attack databases
- eradication: many think a hacked system **can never be trusted again** (rebuild it)
- recovery: back to pre-incident state using backups
	- hardest part: figuring out what data was disclosed
- things that decide the response: type, method, level of success and loss, target, sensitivity, legal rules

## By incident type
- DoS / DDoS
	- before: work with ISP, monitoring, logging, configure devices
	- during: filter by attack traits, call upstream ISP, move the target
	- after: decide protect-and-forget vs prosecute, collect evidence
- Malware
	- before: awareness, IDPS, inventory, tested backups
	- during: scan ports, update tools, check email/firewall/IDPS logs, filter email, block attackers, cut network links
	- after: keep monitoring for re-infection, tell everyone it was handled
	- tracking cookie: collects personal info and sends to attacker
- Unauthorized access (UA)
	- before: central log server in a safe zone, strong password policy
	- during (NIST): isolate, disable, block, lockdown (slide lists "disable" twice)
	- after: close the way in, **assume any accessed data is compromised**
- Inappropriate use (IU): policy violation, like personal use or harassing coworkers
	- **5 criteria for a policy to be enforceable: dissemination (sent), review (read), comprehension (understood), compliance (agreed), uniform enforcement (same for everyone)**
	- during: check the manager's authority and what the CSIRT is allowed to search
	- after: give docs to management, monitor for repeats
- Hybrid: one incident turns into another, contain each part then scan for more
- CSIRT must document and preserve every action (chain of evidence)

---

# Ch7 - IR Recovery and Maintenance (textbook ch8)
## Recovery
- starts after containment and control is back
- first: tell the right people, then incident damage assessment (can take days or weeks)
- identify and fix the vulnerabilities, restore data (full + incrementals or db journals), restore services
- restore confidence: short memo to staff, avoid panic

## Maintenance
- AAR - After-Action Review: from first detection to final recovery
	- do it right after, record it
	- 3 uses: historical record, training case, closure
- plan review: was it used? any AAR notes or deficiency reports not fixed?
- training: cross-train so there are enough skilled people
- rehearsal: exercise steps, find gaps

## Law enforcement and reporting
- org must report crimes
- pro: police are better at evidence
- con: **you lose control of the investigation**
- CSIRT leader reports to CISO and CIO, they may need a press release
- loss analysis: hours spent, recovering data, opportunity cost, legal cost, lost market share, extra security bought early

## Forensics (`ch7 pg.20-47`) (same as my forensics courses)
- private org searching an employee's computer, check
	- policy allows it
	- justified at inception
	- permissible in scope
	- org owns the device
	- authorized by the right manager
- team
	- first response: incident manager, scribe, imager
	- analysis: examiners (know tools) and analysts (know OS and networks)
- 4 steps to collect evidence: identify > authenticate (hash) > collect (no changes, write blocker, bitstream image) > chain of custody
- dead acquisition: power off, pull drive, image it
- tools on slides: FTK (preprocesses and indexes) and EnCase (EnScripts)
- report readers: management, the other side's expert, lawyers, judge, jury
- eDiscovery: search and collect e-docs for a legal team
- anti-forensics: hiding evidence, encryption is the big problem

---

# Ch8 - DR Preparation (textbook ch9)
## Disaster types
- natural vs man-made
- rapid-onset (earthquake) vs slow-onset (drought, slowly wearing the org down)
- DR plan key role: **re-establish operations at the usual (primary) location**

## DR team (`ch8 pg.9-13`)
- CPMT builds the DR team
- sub-teams
	- disaster management (planning and coordination), communications (voice of management)
	- computer recovery (hardware), systems recovery (OS), network recovery, storage recovery, applications recovery, data management
	- vendor contact, damage assessment and salvage, business interface (non-tech), logistics (food, supplies, space)
- special equipment: data recovery software, spare hardware, building blueprints, key phone numbers, emergency supplies

## NIST 7-step DRP process (`ch8 pg.15`)
1. DR planning policy statement
2. review the BIA
3. identify preventive controls
4. create recovery strategies
5. develop the DR plan document
6. testing, training, exercises
7. plan maintenance
- DR policy elements: purpose, scope, roles, resources, training, testing schedule, maintenance schedule, special considerations

## DR plan document
- disaster scenario: description, probability, best/worst/most likely case
- procedures written in this order: during > after > before (same as IR)
- trigger = point when management decides to react
- if the org changes size, location or business > start the CP and BIA again

## IT contingency by system type
- client/server: off-site backups, standard hardware, documented configs, **limit data on clients**
- data communications (LAN/WAN): network docs, **remove single points of failure**, monitoring
- mainframe: off-site backups, vendor-specific config docs, redundant parts

---

# Ch9 - DR Operations (textbook ch10)
## Challenges
- big disasters hit your vendors, community and utilities too, outside help may be days away
- most disasters last hours or a few days

## 5 DR phases **remember the order**
1. Preparation: plans, teams, training (no "prevention" phase, cuz most disasters can't be prevented)
2. Response: **protect human life first**, contain damage, manage communications
3. Recovery: bring back the most time-critical functions, decide if BCP is needed
4. Resumption: bring back the non-critical (secondary) functions, BIA says which
5. Restoration: repair or rebuild the primary site, move back, stand down teams, do the AAR
- trick: **P-R-R-R-R, "please respond, recover, resume, restore"**

## Preparation details
- plan distribution: everyone has access, has read it, understands it
	- copies at office, away from office, online, password-protected
- triggers notify management, employees, emergency services, media
- DR plan goals: reduce injuries and deaths, stabilize, assess, start recovery
- key features: clear roles, alert roster, employee check-in, priorities, documentation
- wallet card: personal emergency info + snapshot of DR plan
- crisis management: focused on people's safety and well-being

## Training and testing
- each sub-team has its own training (hardware team practices rebuilding from scavenged parts, network team keeps wireless gear off-site)
- vertical and horizontal job rotation, practice degraded mode
- same 6 test types as IR: desk check, walk-through, simulation, parallel, full interruption, war gaming
- alert roster: test often cuz contacts change
	- sequential (one person calls everyone) vs hierarchical (call tree)
	- alert message: short script, just enough to know which part of the plan to run
	- "I'm okay" phone line for employees to check in

## Restoration
- repair primary site or move to a new permanent site (rebuild or new location)
- check what insurance covers, check leased equipment contracts
- moving back signals the end of disaster ops
- standing down: release teams to normal jobs
- AAR + official disaster log > final report archived (legal doc for insurance) > **disaster officially over**

---

# Standards PDFs (in `lecture/`)
## NIST CSF - Cybersecurity Framework (CIS-MS-ISAC template guide)
- 6 functions: Govern, Identify, Protect, Detect, Respond, Recover
- trick: **"GIPDRR"**, Govern is new in CSF 2.0
- code like `ID.AM-5` = function (Identify) . category (Asset Management) - subcategory 5
- guide maps each subcategory to a policy template you can copy (e.g. Incident Response Policy, Information Security Policy)
- link to our course
	- Identify = risk management, asset valuation
	- Detect = ch5
	- Respond = ch4, ch6
	- Recover = ch7 to ch9

## CIS Controls v8
- 18 controls, prioritized list of safeguards
	- 1 inventory of enterprise assets, 2 inventory of software, 3 data protection, 4 secure config, 5 account mgmt, 6 access control mgmt
	- 7 vulnerability mgmt, 8 audit log mgmt, 9 email and browser, 10 malware defenses, 11 data recovery, 12 network infrastructure
	- 13 network monitoring and defense, 14 security awareness training, 15 service provider mgmt, 16 application security, 17 incident response mgmt, 18 pen testing
- Implementation Groups (IG)
	- IG1: small org, little IT expertise, "basic cyber hygiene"
	- IG2: has IT staff, sensitive data, includes IG1
	- IG3: security experts, must stop sophisticated attacks, includes IG1 + IG2
- **inventory comes first (control 1 and 2), cuz you can't protect what you don't know you have** (same idea as "know yourself" in ch1)

## BC Gov 6.24 Access Control Security Standard (IMIT 6.24)
- BC gov standard for who gets access to gov systems, effective 2021-11-10
- key ideas: need-to-know and least privilege
- access rights review (5.12)
	- at least annually, more often for high value assets and privileged users
	- also when the employee's job changes, reorgs, new systems, policy changes
- employment status (5.13): remove access on termination, review on job change, can reduce access **before** they leave
- passwords (5.14)
	- min 10 characters, 3 of 4 types (upper, lower, number, symbol), no username or names
	- privileged accounts: at least 15 characters
	- change default passwords right away, change if compromised and report it
	- don't share, write down, or put in scripts
	- mobile devices to gov mail: min 6 characters

---

# Fixes to my week1 note
- "Information security - CIA triad??"
	- yes, InfoSec = protect CIA of info in storage, processing, transmission. CNSS model grew from the CIA triangle
- "confidentiality during transmission time requires the most education??"
	- not in the slides. CNSS cube has education as one of the safeguards, maybe that is what he meant, ?? check with prof
- "from risk identification, find what is going to happen without spending money??"
	- risk identification just finds and documents assets, threats and vulnerabilities, **before** you pick controls that cost money. Maybe he meant acceptance, which is "do nothing" after a cost-benefit check. ?? check slides/recording
- "Attack and threat agent: bro just skipped them"
	- attack = the act of trying to damage an asset, threat agent = a specific instance of a threat (see Key terms above)
- DRP part says "you need to detect the incident, and then recovery"
	- small fix: detecting is the IR plan's job. DRP starts when the incident becomes a disaster and focuses on restoring at the **primary site**
- "recovery means restoring it back to its primary state"
	- close, the slide says the DRP restores operations **at the primary site** (the location), BCP is for the alternate site

---

# Exam Review
1. **What are the 4 parts of contingency planning?**
	1. BIA, IRP, DRP, BCP
	2. IRP = immediate response, DRP = restore primary site, BCP = keep running at alternate site
2. **What is the difference between DRP and BCP?**
	1. DRP restores operations at the primary site
	2. BCP keeps critical functions going at an alternate site while that happens
	3. they can run at the same time
3. **Name the 5 risk control strategies**
	1. defense, transference, mitigation, acceptance, termination
	2. acceptance needs a cost-benefit analysis first
	3. termination removes the asset, acceptance keeps it and lives with the risk
4. **MTD is 72 hrs, RTO is 24 hrs. What is WRT?**
	1. MTD = RTO + WRT > WRT = 72 - 24 = 48 hrs
5. **Backups run every night at midnight. Server dies at 11pm. What is the RPO?**
	1. 1 day (up to 23 hrs of data lost)
6. **Differential vs incremental backup?**
	1. differential = changes since last full, restore needs full + last diff
	2. incremental = changes since last backup, restore needs full + all incrementals
	3. incremental is faster to back up, differential is faster to restore
7. **3 parts in series with R = 0.9 each. System reliability? And in parallel?**
	1. series: 0.9 x 0.9 x 0.9 = 0.729
	2. parallel: 1 - (0.1 x 0.1 x 0.1) = 0.999
8. **MTTF = 990 hrs, MTTR = 10 hrs. Availability?**
	1. MTBF = 1000, A = 990/1000 = 99%
9. **Hot vs warm vs cold site?**
	1. hot = ready now, most expensive
	2. warm = hardware, no apps, hours to days
	3. cold = empty room, cheapest, slowest
10. **E-vaulting vs remote journaling vs database shadowing?**
	1. e-vaulting = batches of data
	2. remote journaling = live transactions
	3. shadowing = both, writes to 2 places at once
11. **3 levels of incident indicators, give an example each**
	1. possible: unfamiliar file
	2. probable: new unknown admin account
	3. definite: logs changed, dormant account used
12. **Signature vs anomaly IDPS?**
	1. signature: known patterns, low false positives, misses new attacks
	2. anomaly: baseline, can catch new attacks, more false positives
13. **NIDPS vs HIDPS?**
	1. NIDPS watches network traffic on a segment, sees more attack types
	2. HIDPS watches files and logs on one host, can see encrypted data
14. **List the 6 plan testing methods, easy to hard**
	1. desk check, structured walk-through, simulation, parallel, full interruption, war gaming
15. **5 phases of DR in order**
	1. preparation, response, recovery, resumption, restoration
	2. response = save lives first
16. **5 criteria for an enforceable policy**
	1. dissemination, review, comprehension, compliance, uniform enforcement
17. **Protect and forget vs apprehend and prosecute?**
	1. protect and forget: get back to business fast
	2. apprehend and prosecute: collect evidence with chain of custody to go after the attacker
18. **EISP vs ISSP vs SysSP?**
	1. EISP = whole org, strategic
	2. ISSP = one issue (email, internet use)
	3. SysSP = one system's config and ACLs
19. **3 things an incident must have (InfoSec incident)**
	1. aimed at org's info assets, realistic chance of success, threatens CIA
20. **Biggest DR budget item? Biggest overall CP budget?**
	1. DR = insurance
	2. overall largest = business continuity
