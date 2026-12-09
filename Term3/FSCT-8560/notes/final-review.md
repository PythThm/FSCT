# Final Review - FSCT-8560
- made from the slides in `lecture/`, Ch01 to Ch06.3
- ?? exam date, format and which chapters count, check the course page
- fixes to my week1 notes and slide typos are near the bottom
- exam Q&A at the very end

---
# Ch01 Information and Network Security Concepts
## Big Picture
- cybersecurity = information security + network security
- Information Security: keep CIA of the info itself
	- also authenticity, accountability, nonrepudiation, reliability
- Network Security: protect the network and its services
	- from unauthorized modification, destruction, disclosure

## CIA Triad
- Confidentiality has 2 parts
	- Data confidentiality: private info not shown to unauthorized people
	- Privacy: you control what info about you is collected and shared
- Integrity has 2 parts
	- Data integrity: data only changed in an authorized way
	- Authenticity: the object is really what it claims to be
	- Nonrepudiation: sender and receiver both get proof, nobody can deny it
	- System integrity: system does its job, nobody messed with it
- Availability: system works fast, authorized users are not denied

## Why Security Is Hard
- not simple, you must think like the attacker
- the fix is often counter-intuitive
- need constant monitoring
- usually an afterthought, people see it as slowing things down
- nobody sees the benefit until a breach happens (classic)

## OSI Security Architecture (ITU-T X.800)
- X.800: a standard way to define security needs
- 3 parts
	- Security attack: any action that hurts the security of info
	- Security mechanism: a process or device that detects, prevents or recovers from an attack
	- Security service: a service that uses mechanisms to stop attacks
- mechanisms come in 2 groups
	- Specific: encipherment, digital signatures, access control, data integrity, authentication exchange, traffic padding, routing control, notarization
	- Pervasive: trusted functionality, security labels, event detection, audit trails, security recovery
- ?? Table 1.2 (services) and 1.3 (mechanisms) are images, check the slides or textbook pg.18 and pg.20-21

## Passive vs Active Attacks
- Passive attack: only watch or learn, does not change anything
	- release of message contents (reading your email)
	- traffic analysis: who talks to who, how often, how big (works even on encrypted traffic)
	- hard to detect cuz nothing changes, so **focus on prevention**
- Active attack: change data or make fake data
	- Masquerade: pretend to be someone else, usually mixed with other attacks
	- Replay: capture a packet, send it again later
	- Data modification: change, delay or reorder a real message
	- Denial of service: stop normal use of the service
	- hard to prevent cuz too many weak points, so **focus on detect and recover**

## STRIDE
- basically a checklist of 6 ways someone can attack a system
- used in threat modeling (finding what can go wrong before it happens)
- example is a banking app
	- Spoofing: pretend to be someone else (login with a stolen password)
	- Tampering: change data (edit the transfer amount)
	- Repudiation: deny you did it (no logs, so nobody can prove it)
	- Information Disclosure: data leaks (see other people's balance)
	- Denial of Service: make it unavailable (flood it until it goes down)
	- Elevation of Privilege: get more access than allowed (normal user > admin)
- **go through the 6 letters for each part of the system, ask "can this happen here?"**

## 3 Kinds of Crypto Algorithms
- Keyless: no key at all
	- hash function: any size input > small fixed size output (digest)
	- PRNG - Pseudorandom Number Generator: looks random but is deterministic
- Single-key (symmetric): same secret key on both sides
	- Block cipher: works on blocks, modes of operation use previous blocks too
	- Stream cipher: works bit by bit
	- MAC - Message Authentication Code: keyed hash
- Two-key (asymmetric): public key + private key
	- digital signature, key exchange, user authentication

## Hash Functions
- h = H(M), main job is data integrity
- a cryptographic hash must be
	- one-way: given the hash, can't find the input
	- collision-free: can't find 2 inputs with the same hash

## MAC - Message Authentication Code
- basically a hash that also needs a secret key, MAC(K, M)
- receiver does the same math, if MAC matches, message was not changed
- attacker can change the message but can't fix the MAC without the key
- 3 ways to use it (Figure 12.4)
	- (a) M || MAC(K, M): integrity only, no secrecy
	- (b) E(K2, [M || MAC(K1, M)]): MAC on plaintext, then encrypt (this is my midterm drawing)
	- (c) E(K2, M) || MAC(K1, E(K2, M)): encrypt first, MAC on the ciphertext
- **use 2 different keys, one for MAC and one for encryption**
- my midterm diagram, `midterm.jpg`
	- sender: payload = IDs + timestamp + M > HMAC(K_mac, payload) > E(K_enc, payload + HMAC)
	- receiver: decrypt with K_enc > recompute HMAC > not same? discard > check IDs and timestamp > ok
	- (the timestamp is what stops replay, the HMAC stops tampering)

## Digital Signature
- works like a MAC but with public key crypto
- hash the message, encrypt the hash with your private key
- anyone with your public key can check it
- to fake it, attacker needs your private key
- **MAC vs signature: MAC uses a shared key, so no nonrepudiation; signature uses a private key only you have**

## Key Management and Certificates
- Key management: generate, store, exchange, replace, use, log the keys
- **crypto is only as safe as the key management**
- CA - Certificate Authority: trusted party that signs your public key
	- CA = E(PR_auth, [T || ID || PU])
- X.509: the standard certificate format (from X.500 directory)
	- recommends RSA but does not force any algorithm
	- fields: version, serial number, signature algorithm ID, issuer name, validity period, subject name, subject public key, issuer unique ID, subject unique ID, extensions, signature
- why certificates are safe to put in public
	- only the CA can change them, any change is detected
- revoke a cert early when
	- user's private key is compromised
	- user is no longer certified by this CA
	- the CA's own cert is compromised
- CRL - Certificate Revocation List: list of revoked but not expired certs, each CA keeps one

## Communications vs Device Security
- Communications security: protect data on the network, done with protocols
- Device security: protect routers, switches, servers, clients
	- Firewall: filter traffic in and out by rules
	- IDS - Intrusion Detection System: find and warn about attacks
	- IPS - Intrusion Prevention System: find and try to stop attacks

## Trust Model
- Trust: willing to be vulnerable to someone, expecting them to behave
- Trustworthiness: how much an entity deserves trust
- Propensity to trust: a person's baseline willingness to trust
- Risk: impact x likelihood
- trust in people (internal users) comes from
	- human resource security (hiring, managing, firing)
	- security awareness and training (**as important as any tech control**)
- trust in other organizations, NIST SP 800-39
	- formal (contracts, SLAs), scalable, bilateral or many-to-many
- trust in info systems = security functionality + security assurance
- 4 ways to build trust
	- Validated: based on evidence you collected (their policies, controls)
	- Direct historical: based on their past track record with you
	- Mediated: a third party both sides trust vouches for them
	- Mandated: an authority orders the trust level

## Standards Orgs
- NIST: US agency, FIPS and SP documents, used worldwide
- ISOC - Internet Society: home of IETF and IAB, publishes RFCs
- ITU-T: UN telecom group, its standards are called Recommendations (X.800, X.509)
- ISO: federation of national standards bodies from 140+ countries

---
# Ch02 TCP/IP Review
- more detail in `week2.md`, here is just the exam stuff
## Layers
- 4 layers: Network > Internet > Transport > Application
- Application: the part you see (HTTP, FTP, DNS)
- Transport: makes segments, uses TCP or UDP
- Internet: routes packets with IP addresses, ICMP lives here
	- ping: test connection, traceroute: show the path

## TCP
- connection-oriented, uses the 3-way handshake
	- A sends SYN > B sends SYN-ACK > A sends ACK
- 6 flags, 1 bit each: SYN, ACK, PSH, URG, RST, FIN
- ISN - Initial Sequence Number: 32-bit, tracks and reassembles packets
	- sender ISN goes with SYN, receiver ISN goes with SYN-ACK
- **flags, ISN and ports are what hackers abuse, so know them**
- ports: two 16-bit fields (source and destination)
	- well-known ports are 0 to 1023, list at IANA
	- more services running = more open ports = more attack surface

## Ports to Know
| Port | Service |
|---|---|
| 20, 21 | FTP |
| 25 | SMTP |
| 53 | DNS |
| 69 | TFTP (router configs) |
| 80 | HTTP |
| 110 | POP3 |
| 119 | NNTP |
| 135 | RPC (Exchange, Active Directory) |
| 139 | NetBIOS |
| 143 | IMAP4 |
| 443 | HTTPS (TLS, from Ch03) |

## UDP
- connectionless, fast but unreliable
- does not check if the receiver is ready

## IP Addressing
- IPv4 = 4 bytes, network part + host part
- Class A: network.node.node.node, 16 million+ hosts
- Class B: network.network.node.node, 65,000+ hosts
- Class C: network.network.network.node, 254 hosts
- subnet mask: tells which bits are network vs host
- different network? packet goes to the gateway
- IPv6: 16 bytes (128-bit), written in hex
	- **many firewalls and IDS don't filter IPv6, attackers use that to sneak past**

---
# Ch03 TLS and IPsec
## What Secure Means Here
- confidentiality, authentication, message integrity, access and availability
- Alice and Bob talk, Trudy is the intruder
- what Trudy can do
	- eavesdrop, insert messages, spoof the source address
	- hijacking: take over a live connection
	- denial of service

## Breaking Encryption
- ciphertext-only attack: Trudy only has ciphertext
	- brute force (try all keys) or statistical analysis
- known-plaintext attack: Trudy has some plaintext + matching ciphertext
- chosen-plaintext attack: Trudy picks plaintext and gets its ciphertext

## Symmetric Crypto
- both sides share one key, problem is how to share it safely
- substitution cipher: swap each letter for another
	- monoalphabetic: one fixed swap table
	- polyalphabetic: cycle through n tables (M1, M3, M4, M3, M2...)
- DES - Data Encryption Standard
	- 56-bit key, 64-bit blocks, cipher block chaining
	- brute forced in under a day, so weak now
	- 3DES: encrypt 3 times with 3 keys
- AES - Advanced Encryption Standard
	- replaced DES in 2001
	- 128-bit blocks, keys of 128, 192 or 256 bits
	- 1 sec to brute force DES = 149 trillion years for AES

## Public Key Crypto and RSA
- public key K+ known to all, private key K- known only to owner
- RSA key setup
	1. pick 2 big primes p and q
	2. n = pq, z = (p-1)(q-1)
	3. pick e < n with no common factor with z
	4. pick d so that ed mod z = 1
	5. public key = (n, e), private key = (n, d)
- encrypt: c = m^e mod n, decrypt: m = c^d mod n
- slide example: p=5, q=7 > n=35, z=24, e=5, d=29
	- m=12 > c = 12^5 mod 35 = 17 > 17^29 mod 35 = 12
- order doesn't matter: K-(K+(m)) = m = K+(K-(m))
	- that's why the same keys work for encryption AND signatures
- why secure? because factoring a huge n into p and q is very hard
- RSA is slow, DES is 100x+ faster
	- **so use RSA only to send a symmetric session key KS, then use KS for the data**

## Authentication Protocols (ap1.0 to ap5.0)
- the slides keep fixing one hole at a time
- ap1.0: "I am Alice" > Trudy just says it too
- ap2.0: + Alice's IP address > Trudy spoofs the IP
- ap3.0: + password > Trudy records it and plays it back (playback attack)
- ap3.1: + encrypted password > playback still works, Trudy replays the encrypted blob
- ap4.0: Bob sends a nonce R, Alice returns K_AB(R)
	- Nonce: a number used only once
	- stops replay cuz R is new every time
	- downside: needs a shared symmetric key
- ap5.0: nonce + public key, Alice returns K-A(R), Bob checks with K+A
	- hole: man-in-the-middle, Trudy gives Bob HER public key
	- fix: certified public keys (CA)
- **nonce = the answer to replay attacks** (sequence numbers in TLS and IPsec do the same job)

## Signatures, Digests, CA
- digital signature: Bob signs with K-B, anyone checks with K+B
	- proves Bob signed it, nobody else did, and he signed m not m'
	- nonrepudiation: Alice can take it to court
- message digest: sign H(m) not the whole m, cuz public key on big data is slow
- Internet checksum is a bad hash
	- "IOU100.99BOB" and "IOU900.19BOB" give the same checksum
- MD5: 128-bit digest, SHA-1: 160-bit digest
- why we need a CA: pizza prank
	- Trudy signs a pizza order as Bob, sends HER public key saying it's Bob's
	- store verifies it fine, Bob gets 4 pepperoni pizzas (and hates pepperoni)
- CA binds a public key to an identity, signs it with the CA private key
- to get Bob's real key: get his cert > check it with the CA's public key

## Secure Email
- confidentiality only
	- Alice makes a random symmetric key KS
	- sends KS(m) + K+B(KS)
	- Bob uses K-B to get KS, then KS to read m
- integrity + authentication only
	- Alice sends m + K-A(H(m)), message in the clear
- all three: Alice uses 3 keys
	- her private key (sign), Bob's public key (wrap KS), new KS (encrypt)
	- ?? slide asks "what are Bob's complementary actions?"
	- my answer: K-B to get KS > KS to decrypt > K+A to check signature > compare hashes

## TLS - Transport Layer Security
- sits above TCP, used by HTTPS on port 443
- gives confidentiality (symmetric), integrity (hash), authentication (public key)
- SSL is deprecated since 2015, TLS 1.3 is from 2018
- 4 parts: handshake > key derivation > data transfer > connection closure
- toy t-tls handshake: TCP handshake > hello > cert > Bob sends K+(MS)
	- MS - Master Secret: used to make all other keys
	- problem: 3 RTT before any data
- 4 keys from a KDF - Key Derivation Function
	- Kc: encrypt client > server, Mc: MAC client > server
	- Ks: encrypt server > client, Ms: MAC server > client
	- **never use one key for two jobs**
- data is split into records, each has its own MAC
	- why? because a MAC at the very end means no check until the connection closes
- attacks on the stream and fixes
	- reordering or replay > TLS sequence number inside the MAC, or nonce
	- truncation attack: fake TCP FIN cuts data short > record type field (0 = data, 1 = close)
- record = Kc(length, type, data, MAC)
- TLS 1.3 vs 1.2
	- 5 cipher suites instead of 37
	- Diffie-Hellman only for key exchange (no RSA)
	- authenticated encryption (encrypt + auth in one step)
	- 4 suites based on AES, HMAC with SHA-256 or SHA-384
- TLS 1.3 handshake = 1 RTT
	- client hello (suites + DH guess) > server hello (pick + signed cert) > client checks cert, sends request
- 0-RTT: resume an old session, send data in the first message
	- **0-RTT is vulnerable to replay**, ok only for things like HTTP GET that don't change the server

## IPsec
- encryption, authentication, integrity at the IP datagram level
- protects user traffic AND control traffic (BGP, DNS)
- Transport mode vs Tunnel mode
	- transport: only the payload is protected
	- tunnel: whole datagram encrypted, wrapped in a new IP header (VPN between routers)
- AH vs ESP
	- AH - Authentication Header: source auth + integrity, NO confidentiality
	- ESP - Encapsulating Security Payload: auth + integrity + confidentiality, used way more
- SA - Security Association: one-way "connection" set up before sending
	- **IP is connectionless but IPsec is connection-oriented**
	- holds SPI, source and dest IP, encryption type and key, integrity type and key
	- SPI - Security Parameter Index: 32-bit ID of the SA
- ESP tunnel packet: new IP hdr | ESP hdr (SPI, seq #) | [original IP hdr | payload | ESP trailer] | ESP auth (MAC)
	- [ ] part is encrypted, ESP hdr to trailer is authenticated
	- trailer has padding for block ciphers
- what R1 does: add trailer > encrypt > add ESP header > make MAC > add MAC > new IP header
- sequence numbers stop replay
	- starts at 0 for each new SA, +1 per packet
	- receiver uses a sliding window, not a list of all packets
- SPD - Security Policy Database: WHAT to do (use IPsec or not, which SA)
- SAD - Security Association Database: HOW to do it (keys, algorithms), looked up by SPI
- can Trudy in the middle (no keys)...
	- see contents, src/dest IP, protocol, port? no, all inside the encrypted part (tunnel mode)
	- flip bits? no, the MAC catches it
	- pretend to be R1? no, she can't make a valid MAC
	- replay? no, sequence numbers
- IKE - Internet Key Exchange: sets up SAs automatically
	- why? because manual keying for 100s of VPN endpoints is impossible
	- auth with PSK - Pre-Shared Key, or PKI (certs, like the TLS handshake)
	- phase 1: make a two-way IKE SA (aka ISAKMP SA)
		- aggressive mode: fewer messages
		- main mode: hides identities, more flexible
	- phase 2: use it to negotiate the pair of IPsec SAs
- IPsec peers: host-host, router-router, or router-host

---
# Ch04 Malicious Software
## How to Classify Malware
- first by how it spreads, then by what it does (payload)
- 3 ways to spread
	- infect existing content (viruses)
	- exploit a vulnerability (worms, drive-by downloads)
	- social engineering (trojans, phishing)
- old splits
	- needs a host program (virus) vs standalone (worm, trojan, bot)
	- replicates (virus, worm) vs doesn't (trojan, spam)
- Blended attack: uses many infection methods at once to spread faster

## Attackers
- Attack kits (crimeware): toolkits so even novices can build malware
- attackers moved from lone people to organized crime, activists, governments
	- big underground economy selling kits, access, stolen data
- APT - Advanced Persistent Threat
	- well funded, picks specific targets, stays hidden for a long time
	- Advanced: tools picked carefully (not always fancy)
	- Persistent: keeps going for a long time
	- Threat: organized, capable, determined attackers
	- examples: Aurora, RSA, APT1, Stuxnet

## Viruses
- parasitic code that attaches to an executable and copies itself
- 3 parts
	- Infection mechanism (infection vector): how it spreads
	- Trigger (logic bomb): when the payload goes off
	- Payload: what it does besides spreading
- 4 phases: dormant > propagation > triggering > execution
	- not all viruses have a dormant phase
- by target
	- Boot sector infector: infects the MBR, spreads on boot
	- File infector: infects executable files
	- Macro virus: infects macro or script code in documents
	- Multipartite: infects in many ways
- by concealment
	- Encrypted: new random key each copy, no fixed pattern
	- Stealth: whole virus hides from AV
	- Polymorphic: changes its look every infection, beats signatures
	- Metamorphic: rewrites itself fully, can change behavior too
- why macro viruses are bad
	- platform independent, infect documents not programs
	- spread easily cuz docs are shared all the time
	- file access controls don't help much

## Worms
- actively looks for more machines to infect, no host needed
- spreads through email or IM, file sharing, remote execution, remote file access, remote login
- same 4 phases as a virus
- target discovery (scanning)
	- Random: probe random IPs, lots of traffic, noisy
	- Hit list: attacker builds a list first, very fast, hard to notice
	- Topological: use info on the victim to find more hosts
	- Local subnet: infected host behind the firewall attacks its own LAN
- Morris worm: 1988, UNIX
	- tried remote login as a real user, a finger bug, and a sendmail debug trapdoor
- newer worm tech: multiplatform, multi-exploit, ultrafast spreading, polymorphic, metamorphic, carries other payloads, zero-day
- Zero-day exploit: uses a bug nobody knew about until the attack

## Web and User-Side Stuff
- Mobile code: code shipped to your machine and run without you asking
	- Java applets, ActiveX, JavaScript, VBScript
- Drive-by download: visit a bad page > browser bug > malware installs silently
	- doesn't spread itself, waits for visitors
- Watering-hole attack: find sites your targets visit, infect those
- Malvertising: pay for ads that carry malware, no site hacking needed
- Clickjacking (UI redress attack): invisible layer over a real button, you click the attacker's thing
	- can also steal keystrokes with invisible frames
- Spam: unsolicited bulk email, mostly sent by botnets, carries malware and phishing
- Trojan horse: looks useful, hides bad code, 3 models
	- does the real job + a separate bad thing
	- does the real job but modified to be bad or hide bad stuff
	- fully replaces the real job with a bad one

## Payloads
- System corruption
	- delete data, show messages, ransomware, rewrite BIOS, hit industrial control systems (Stuxnet)
	- Logic bomb: code that "explodes" when a condition is met
- Attack agent
	- Bot (zombie, drone): your PC secretly used to attack others
	- Botnet: group of bots acting together
	- uses: DDoS, spam, sniffing, keylogging, spreading malware, ad add-ons, attacking IRC, rigging polls and games
	- remote control facility (C&C) is what makes a bot a bot
		- **worm vs bot: worm runs itself, bot is controlled from a central place**
		- C&C over IRC, then HTTP (hidden), then P2P (no single point of failure)
- Information theft
	- Keylogger: records keystrokes to steal passwords
	- Spyware: monitors lots of activity, came after anti-keylogger defences
	- Phishing: fake message from a trusted source
	- Spear-phishing: phishing researched and crafted for one person
- Stealthing
	- Backdoor (trapdoor): secret way in that skips normal login, often a listener on an odd port
	- Rootkit: hidden tools that keep root access and hide evidence
		- Persistent: runs every boot
		- Memory based: no files, gone after reboot
		- User mode: hooks API calls, changes results
		- Kernel mode: hooks native kernel APIs
		- Virtual machine based: puts the real OS inside a VM it controls
		- External mode: lives in BIOS or system management mode

## Countermeasures
- prevention elements: policy, awareness, vulnerability mitigation, threat mitigation
	- patch everything > set access controls > train users
- if prevention fails: detection > identification > removal
- good countermeasure needs: generality, timeliness, resiliency, minimal DoS cost, transparency, global and local coverage
- 4 generations of AV
	- 1st: simple scanners, need a signature
	- 2nd: heuristic scanners, rules + integrity checking
	- 3rd: activity traps, catch malware by what it does
	- 4th: full-feature, all of the above together
- behavior-blocking software: watches programs live, blocks bad actions
	- limit: code must run first, so some harm can happen
- perimeter scanning: AV on firewall, IDS, email and web proxy
	- Ingress monitor: at the border, catches stuff coming in
	- Egress monitor: catches outgoing scanning, finds the infected source
- worm defences, classes A to F
	- A signature-based scan filtering
	- B filter-based containment (worm content)
	- C payload-classification-based containment
	- D TRW - Threshold Random Walk scan detection
	- E rate limiting
	- F rate halting (block when over a threshold)

## DDoS - Distributed Denial of Service
- flood a system with junk so real users can't get in
- eats either host resources or network bandwidth
- building the attack network needs: DDoS software, a common vulnerability, a scanning strategy
	- same 4 scanning types as worms
- 3 lines of defence
	- prevention and preemption: before the attack
	- detection and filtering: during the attack
	- source traceback and identification: during and after

---
# Ch05-1 Firewalls
## Why and What
- every org needs internet, but that lets the outside reach in
- securing every host alone is not enough or too expensive
- Firewall: a single choke point between inside and internet
- 3 design goals
	- all traffic in and out must pass through it
	- only traffic allowed by policy gets through
	- the firewall itself can't be hacked
- what policy can filter on
	- IP address and protocol values (IP, port, direction)
	- application protocol (allowed app data)
	- user identity (users who logged in securely, like IPsec)
	- network activity (time of request, etc.)
- what a firewall gives you
	- keeps bad users and services out, stops IP spoofing and routing attacks
	- a place to monitor security events
	- a platform for non-security stuff (NAT, logging) and for IPsec VPN
- limits
	- can't stop attacks that go around it (dial-up, etc.)
	- weak against insider threats
	- can't stop wireless talk between local systems
	- laptop or USB infected outside, then plugged in inside

## Packet Filtering Firewall
- checks each packet header (IP, port, protocol) against rules
- strengths: simple, fast, users don't notice it
- weaknesses
	- doesn't look at app data, so app attacks get through
	- weak logging
	- no advanced user auth
	- vulnerable to TCP/IP stack tricks
	- easy to misconfigure
- attacks on it and fixes
	- IP address spoofing: outside packet uses an inside source IP > drop inside-source packets on the outside interface
	- Source routing: sender picks the route to skip checks > drop all source-routed packets
	- Tiny fragment: TCP header split across tiny fragments > first fragment must have enough TCP header

## Other Firewall Types
- Stateful inspection: packet filter + a table of open TCP connections
	- only lets in packets that match a known connection
- Application-level gateway (application proxy)
	- relays app traffic, can allow only some features
	- no proxy code for an app = that app is blocked
	- more secure than packet filter, but more overhead
- Circuit-level gateway (circuit-level proxy)
	- no end-to-end TCP, it makes 2 connections and relays
	- decides which connections are allowed, doesn't check content
	- used when admin trusts inside users, example is SOCKS
- **packet filter vs stateful vs app gateway: more checking = more secure but slower**

## Where Firewalls Live
- Bastion host: hardened critical box running the proxies
	- secure OS, only needed services
	- each proxy small, independent, logs everything, runs as non-root, almost no disk access
- Host-based firewall: software on one host, usually a server
	- rules fit that host, works no matter the topology, extra layer
- Personal firewall: on a PC or home router
	- main job: block unauthorized remote access
	- can also watch outgoing traffic for worms
- DMZ: separate network for public servers (web, mail, DNS)
- topologies
	- Host-resident: personal or server firewall
	- Screening router: one router with packet filtering (SOHO)
	- Single bastion inline: one firewall between inside and outside router
	- Single bastion T: same but a 3rd interface to a DMZ
	- Double bastion inline: DMZ sandwiched between 2 firewalls
	- Double bastion T: DMZ on its own interface of the bastion
	- Distributed: many firewalls managed together, big orgs

---
# Ch05-2 iptables
## Terms
- Filtering point: where rules are checked
- Table: a list of rules (filter is the default, also nat, mangle)
- Chain: rules for one filtering point (INPUT, OUTPUT, FORWARD, PREROUTING, POSTROUTING)
- Target: what to do when a rule matches
- iptables can filter, forward, NAT and mangle (change) packets

## Targets
- stop checking more rules
	- ACCEPT: let it go to the next step
	- DROP: throw it away, no reply
	- REJECT: throw it away AND tell the sender
- keep checking
	- LOG: write a log entry, then move to the next rule
- **DROP vs REJECT: DROP is silent, REJECT sends a reply (friendlier, but tells scanners you exist)**

## Default Policy
- every chain has one, default is ACCEPT
- high-security box: set default to DROP
	- then only packets matching an ACCEPT rule get through

## Commands
- `iptables -t filter -L INPUT`: list rules (-L = list)
- `iptables -D INPUT 1`: delete rule 1
- `iptables -F INPUT`: flush (delete) all rules in the chain
- `iptables -A INPUT -s 192.168.10.100 -j DROP`: block a host
	- -A append to end, -s source, -j jump to target
- `iptables -A INPUT -p icmp -j DROP`: block ping (list of protocols in `/etc/protocols`)
- `iptables -A INPUT -m tcp -p tcp --dport 23 -j DROP`: block telnet
	- incoming = --dport, ranges like --dport 1:1024
- `iptables -A INPUT -p icmp -s 192.168.125.125 -j DROP`: all criteria must match
- `iptables -A OUTPUT -m tcp -p tcp -d 10.10.10.10 --dport 80 -j DROP`: block an outside website
	- swap DROP for LOG to allow but record it
- save and load
	- `iptables-save > /etc/iptables.rules`
	- `iptables-restore < /etc/iptables.rules` (slide has the arrow wrong, see fixes)
	- rules are lost on reboot unless saved
	- front ends: firewalld (RHEL), UFW (Ubuntu)

## NAT
- DNAT - Destination NAT: servers behind the firewall, reachable from outside
- SNAT - Source NAT: inside network with static private IPs
- MASQUERADE: inside network with DHCP private IPs
	- `iptables -t nat -A POSTROUTING -j MASQUERADE`

---
# Ch06 Intrusion Detection
## Intruders
- 3 classes (by access)
	- Masquerader: outsider using a real user's account
	- Misfeasor: real user going where they shouldn't, or misusing access
	- Clandestine user: takes admin control to hide from audit
- 4 types (by motive)
	- Cyber criminals: money, ID theft, data ransoming, meet in underground forums
	- Activists (hacktivists): political cause, low skill, defacement and DoS
	- State-sponsored: spying and sabotage, these are the APTs
	- Others: classic hackers for the challenge, hobby hackers with kits
- 3 skill levels
	- Apprentice (script kiddie): uses existing tools, most common, easiest to stop
	- Journeyman: modifies tools, finds similar new bugs
	- Master: finds brand new bug types, writes new kits, hardest to stop
- criminal hackers: fast in and out, so IDS is less useful against them
- CERT - Computer Emergency Response Team: shares vulnerability info
	- hackers read CERT reports too, so **patch fast**
- insider attacks: hardest to detect, revenge or entitlement
	- least privilege, log what users access and type, strong auth
	- on termination: remove access, image their drive before reuse (evidence!)

## Intrusion Steps
- target acquisition and info gathering > initial access > privilege escalation > info gathering or system exploit > maintaining access > covering tracks
- examples: remote root, web defacement, password cracking, copying card DBs, sniffing, pirated software, unsecured modem, pretending to be an exec, unattended workstation

## IDS Basics
- RFC 2828 definitions
	- Security intrusion: someone gets or tries to get access without permission
	- Intrusion detection: service that watches events and warns in (near) real time
- IDS = second line of defence (firewall is the first)
- assumes intruder behavior is different from a normal user, and you can measure it
- why use it
	- catch intruders fast before damage
	- works as a deterrent
	- learn attack techniques to improve prevention
- 3 kinds
	- HIDS - Host-based IDS: watches one host
	- NIDS - Network-based IDS: watches network traffic and protocols
	- Distributed or hybrid: many sensors (host + network) > one central analyzer
- 3 parts: sensors (collect data) > analyzers (decide) > user interface
- profile overlap (Figure 8.1)
	- normal users and intruders have overlapping behavior
	- **loose rules = more false positives, tight rules = more false negatives, you can't win both**
- requirements: runs nonstop, fault tolerant, resists subversion, low overhead, follows policy, adapts, scales, degrades gracefully, reconfigurable on the fly

## Anomaly vs Signature Detection
- Anomaly detection: learn normal behavior, flag what's different
	- Statistical: univariate, multivariate, time-series models
	- Knowledge-based: expert system rules of normal behavior
	- Machine learning: model built from training data
	- good for: DoS, scanning, worms
	- can catch new attacks, but more false alarms
- Signature / heuristic (misuse) detection: match known bad patterns or rules
	- signatures in AV, scanning proxies, NIDS
	- rule-based heuristic: rules for known attacks or suspicious behavior
	- SNORT is a rule-based NIDS
	- good for: app, transport and network layer recon and attacks, unexpected services, policy violations
	- **only catches known attacks**
- SPA - Stateful Protocol Analysis: a type of anomaly detection
	- compares traffic to vendor profiles of normal protocol behavior (not org-specific)
	- tracks protocol states, downside is high resource use

## NIDS
- sensors at chosen points, check packets in (near) real time
- network, transport and app layers
- parts: sensors, management servers, consoles
- Inline sensor: traffic must pass through it
	- can be built into a firewall or switch, or standalone
	- main reason: it can BLOCK attacks (so it's IDS + IPS)
- Passive sensor: watches a copy of the traffic
	- faster cuz it adds no delay
	- monitoring interface has no IP and is in promiscuous mode, management interface has an IP
- prevention capabilities
	- passive only: session sniping (send TCP RST to both ends)
	- inline only: inline firewalling, bandwidth throttling, cleaning malicious content
	- both: reconfigure other devices (firewall, router), run a script
- NBA - Network Behavior Analysis: looks at flow stats for odd traffic
	- finds DDoS, worms, backdoors, policy violations
	- flow data: src/dest IP, ports or ICMP type, packets and bytes, start and end time
- NIDS logs: timestamp, session ID, alert type, rating, protocols, IPs, ports, bytes, decoded payload, state info

## IETF IDWG (2007)
- RFC 4766: requirements for IDMEF
- RFC 4765: IDMEF - Intrusion Detection Message Exchange Format, data model in XML
- RFC 4767: IDXP - Intrusion Detection Exchange Protocol, with mutual auth, integrity, confidentiality
- model: data source > sensor > event > analyzer > alert > manager > notification > operator

## Honeypots
- decoy system, no real production value
	- lure attackers away from real systems
	- collect info on them
	- keep them busy so admins can respond
- **any traffic to it is suspicious, any outbound traffic from it means it's compromised**
- low interaction vs high interaction
	- low: software that fakes services, less real, cheap, good as an IDS early warning
	- high: real OS and apps, more real, keeps attackers longer, costs more, can be used to attack others if owned
- can sit outside the firewall, in the DMZ, or inside

## Snort
- architecture: packet decoder > detection engine > logger / alerter
- rule = header (action, protocol, src IP, src port, direction, dest IP, dest port) + options (keyword: arguments)
- actions
	- alert: alert + log
	- log: log only
	- pass: ignore
	- activate: alert + turn on a dynamic rule
	- dynamic: idle until activated, then logs
	- drop: iptables drops + log
	- reject: drop + log + TCP reset or ICMP port unreachable
	- sdrop: drop, no log

---
# Evaluating IDS (Ch06, Ch06.2, Ch06.3)
## Confusion Matrix
- TP: attack and alarm (good)
- TN: normal and no alarm (good)
- FP: normal but alarm (false alarm)
- FN: attack but no alarm (missed, the worst one)
- formulas
	- TPR = recall = detection rate = TP / (TP + FN)
	- FPR = false alarm rate = FP / (FP + TN)
	- Precision = TP / (TP + FP)
	- Accuracy = (TP + TN) / all
- Precision: % of the alarms that are real
- Recall: % of the real attacks that got an alarm
- ?? the slide with the full metric list is an image, check Ch06 slides

## ROC - Receiver Operating Characteristic
- graph: FPR on X axis, TPR on Y axis
- shows the trade-off, benefit (TP) vs cost (FP)
- discrete classifier: gives only a label, so it's one point on the graph
- change the threshold > get a new point > connect them = ROC curve
- slide example, 10 attacks and 10 normal
	- thr 0.7: TP 2, FN 8, FP 1, TN 9 > FPR = 1/10 = 0.1, TPR = 2/10 = 0.2
	- thr 0.54: TP 5, FN 5, FP 1, TN 9 > FPR = 0.1, TPR = 0.5
	- lower threshold caught more attacks for the same false alarms
- AUC - Area Under the Curve: one number to compare classifiers
	- between 0 and 1, random guessing = 0.5 (diagonal line)
	- **AUC = chance it ranks a random attack higher than a random normal**
- ROC vs PR (precision-recall) space
	- when normal traffic is way bigger (skew 1:10), ROC still looks good but PR drops
	- why? because precision feels the huge number of negatives, ROC doesn't
	- theorem: a curve wins in ROC space if and only if it wins in PR space (same data)

## Multi-Class Confusion Matrix (Ch06.2 exercises)
- rows = actual identity, columns = detected identity
- for each user k
	- TP = the diagonal cell (k, k)
	- FN = rest of row k (user k called someone else)
	- FP = rest of column k (others called user k)
	- TN = everything else
- try it on Exercise II as I read it: rows 40 2 3 / 0 30 1 / 5 4 6
	- ?? text came out messy, rows don't add up to 50, 30, 15, check the slide
	- user 1: TP 40, FN 5, FP 5, TN 41
	- TPR = 40/45 = 0.89, FPR = 5/46 = 0.11, precision = 40/45 = 0.89
- ?? Exercise I numbers also came out messy, check the slide matrix

## Base-Rate Fallacy (Axelsson paper)
- basically when real attacks are super rare, most alarms are false even with a "good" IDS
- doctor example
	- test is 99% accurate, disease hits 1 in 10,000
	- you test positive, chance you're sick is only about 1%
	- why? because there are way more healthy people, so their 1% false positives outnumber the real cases
- Bayes: P(I|A) = P(I) x P(A|I) / [P(I) x P(A|I) + P(¬I) x P(A|¬I)]
	- P(I|A): Bayesian detection rate, chance an alarm is a real intrusion
	- P(A|I): detection rate (TPR)
	- P(A|¬I): false alarm rate (FPR)
- paper's setup
	- 1,000,000 audit records a day, 2 intrusions a day, 10 records each
	- P(I) = 20 / 1,000,000 = 2 x 10^-5
- results
	- perfect detection (1.0) + FPR of 1 x 10^-5 > P(I|A) about 66%
	- detection 0.7, same FPR > about 58%
	- the paper's worse scenario > about 2%, nobody cares about alarms then
- **the limit of an IDS is not detecting attacks, it's suppressing false alarms**
- **FPR needs to be under about 1 in 100,000 per event**
- P(¬I|¬A) is near 1, so "no alarm" is reliable, the problem is only too many false alarms
- (for forensics: a single IDS alert is weak evidence by itself, need to back it up)

---
# Ch06.1 Host-Based IDPS
## Basics
- watches one host: its traffic, system logs, processes, file changes, config changes
- uses agents installed on the host, agent can also block if prevention is on
- agent protects one of
	- a server (OS + common apps)
	- a client (OS + email, browser)
	- an application service (web or DB server) = application-based IDPS
- appliance-based agents sit inline right in front of the host
- deploy on critical hosts: public servers, servers with sensitive data
- **HIDS can see inside encrypted traffic cuz it sees it after decryption, NIDS can't**
- pick locations by: cost, OS and app support, how important the host is, network bandwidth

## Architecture
- Shim: code placed between existing layers, intercepts and checks data, allows or denies
	- needed for prevention
- no shim: just reads logs and file changes
	- less intrusive, less chance of breaking the host
	- less effective, can't prevent anything
- agent vs appliance
	- agent on host: better detection cuz direct access
	- appliance: use when the host OS isn't supported

## What It Detects
- 5 types: code, logs, network traffic, network config, file system
- code analysis
	- code behavior analysis: run it in a sandbox first, compare to good and bad profiles
	- buffer overflow detection: look for overflow patterns and bad memory access
	- system call monitoring: knows which process should call what
	- application and library lists: allow / deny lists of apps and DLLs
- network traffic: analysis like a NIDS + a host firewall per app
- network config monitoring: detect changes to interfaces (wired, wireless, VPN, modem)
- file system monitoring
	- file integrity checking: hash critical files, compare to baseline, only after the fact
	- file attribute checking: owner and permission changes, only after the fact
	- file access attempts: filesystem shim can stop bad access in real time
- log analysis: system events, audit records (logins, policy changes), application events
- logs saved: timestamp, alert type, rating, event details (IP, port, file path, user ID), prevention action taken

## Limits
- alert generation delays: some checks run only hourly or a few times a day
- centralized reporting delays: alerts sent in batches every 15 to 60 min
- host resource usage: uses CPU, memory, disk, shims slow things down
- conflicts with existing controls: may disable or clash with personal firewall, VPN client
- rebooting hosts: updates may need a reboot

## Prevention and Other Features
- prevention: block code from running, block traffic, host firewall, stop file access or changes
- others: removable media restriction, audiovisual device monitoring (mic, cam turned on = maybe owned), host hardening, process status monitoring (restart stopped services), traffic sanitization
- implementation
	- test > small pilot in production > tune > roll out
	- **keep prevention OFF until it's tuned**
	- secure how the management server authenticates to agents

---
# Fixes
## My week1 Notes
- "encryption will not work on passive attack"
	- half right, encryption DOES stop release of message contents
	- it does NOT stop traffic analysis, attacker still sees who, when, how much
	- fix: "encryption won't stop traffic analysis, use traffic padding for that"
- "sequence number will eliminate the attack, but not useful ... stateful"
	- seq numbers are actually used, IPsec and TLS both use them against replay
	- IPsec keeps a sliding window so it doesn't track every packet
	- ?? check what he meant by "stateful", maybe he meant it needs connection state
- "best approach is token"
	- ?? check slides, the Ch03 answer to replay is a nonce (a one-time number)
	- a nonce is basically a one-time token, so probably the same idea
- "stride might be bad there might be a 5% chance of it failing"
	- ?? no 5% in the slides, ask the prof or check the recording

## Slide Typos
- Ch01 "Asymmetric Algorithms": says "use a single key", should be TWO keys (public + private)
- Ch02 ports: TFTP 69 is UDP not TCP, DNS 53 is mostly UDP (TCP for zone transfers)
- Ch02 "first 1023 ports are well-known": it's 0 to 1023
- Ch03 TLS 1.3 is RFC 8446, not 8846
- Ch03 TLS 1.3 HMAC uses SHA-256 or SHA-384, slide says "284"
- Ch05-2 "telnet, which uses port 22": telnet is 23, SSH is 22 (the example rule uses 23, correct)
- Ch05-2 "-L specifies the INPUT chain": -L means list, INPUT is the chain name after it
- Ch05-2 `iptables-restore> /etc/iptables.rules` is WRONG
	- `>` would overwrite (wipe) your saved file
	- fix: `iptables-restore < /etc/iptables.rules`

---
# Exam Q&A
1. **Passive vs active attack?**
	1. passive: watch only (release of contents, traffic analysis), prevent it
	2. active: change things (masquerade, replay, modification, DoS), detect and recover
2. **MAC vs hash vs digital signature?**
	1. hash: no key, integrity only
	2. MAC: shared secret key, integrity + auth, no nonrepudiation
	3. signature: private key, integrity + auth + nonrepudiation
3. **Draw secure message with HMAC + encryption, sender and receiver**
	1. sender: payload (IDs, timestamp, M) > HMAC(K_mac) > E(K_enc, payload + HMAC)
	2. receiver: decrypt > recompute HMAC and compare > check IDs and timestamp
	3. HMAC = integrity, encryption = confidentiality, timestamp = no replay
4. **Why does RSA get used with a session key?**
	1. RSA is slow, symmetric is 100x+ faster
	2. RSA sends KS once, KS encrypts the data
5. **How does a nonce stop replay? What's left?**
	1. new R each time, old answers are useless
	2. ap5.0 still open to MITM, fix with CA certs
6. **4 TLS keys and why separate?**
	1. Kc, Mc, Ks, Ms, made by a KDF from the master secret
	2. one key per job per direction is safer
7. **TLS attacks and fixes?**
	1. replay or reorder > TLS seq # in MAC, nonce
	2. truncation > record type (close record)
	3. 0-RTT > open to replay, only for safe requests
8. **AH vs ESP, transport vs tunnel?**
	1. AH: auth + integrity, ESP: + confidentiality
	2. transport: payload only, tunnel: whole datagram + new header
9. **SPD vs SAD?**
	1. SPD: what to do (use IPsec? which SA?)
	2. SAD: how to do it (keys, algorithms), found by SPI
10. **IKE phases?**
	1. phase 1: IKE (ISAKMP) SA, aggressive or main mode
	2. phase 2: negotiate the IPsec SA pair
11. **Virus vs worm vs trojan vs bot?**
	1. virus: needs a host file, spreads when run
	2. worm: standalone, spreads itself over the network
	3. trojan: looks useful, hides bad code, doesn't replicate
	4. bot: controlled remotely by C&C
12. **Polymorphic vs metamorphic?**
	1. polymorphic: changes its look (code), same behavior
	2. metamorphic: rewrites itself fully, can change behavior too
13. **Worm scanning strategies?**
	1. random, hit list, topological, local subnet
14. **Rootkit types?**
	1. persistent, memory-based, user mode, kernel mode, VM-based, external mode
15. **Firewall types, good for / bad for?**
	1. packet filter: fast, simple / no app checks, weak logs
	2. stateful: tracks connections / still no deep app check
	3. app gateway: very secure, feature control / slow, needs proxy per app
	4. circuit gateway: controls connections / doesn't check content
16. **3 packet filter attacks and fixes?**
	1. IP spoofing > drop inside-source packets from outside
	2. source routing > drop source-routed packets
	3. tiny fragment > first fragment must hold enough TCP header
17. **Write an iptables rule to block incoming telnet from 10.0.0.5**
	1. `iptables -A INPUT -s 10.0.0.5 -m tcp -p tcp --dport 23 -j DROP`
18. **DROP vs REJECT vs LOG?**
	1. DROP: silent discard, REJECT: discard + reply, both stop rule checking
	2. LOG: write log, keeps checking rules
19. **DNAT vs SNAT vs MASQUERADE?**
	1. DNAT: let outside reach inside servers
	2. SNAT: static private IPs out to internet
	3. MASQUERADE: DHCP private IPs out to internet
20. **Masquerader vs misfeasor vs clandestine user?**
	1. outsider using a real account / insider abusing access / admin hiding from audit
21. **Anomaly vs signature detection?**
	1. anomaly: finds new attacks / more false alarms
	2. signature: accurate for known / misses new ones
22. **Inline vs passive NIDS sensor?**
	1. inline: can block / adds delay
	2. passive: no delay / can only do session sniping (TCP RST)
23. **Low vs high interaction honeypot?**
	1. low: fake services, cheap, less real
	2. high: real system, keeps attacker longer, costly, risky if owned
24. **Given TP, FP, TN, FN, find TPR, FPR, precision**
	1. TPR = TP/(TP+FN), FPR = FP/(FP+TN), precision = TP/(TP+FP)
25. **What is the base-rate fallacy and why does it matter for IDS?**
	1. attacks are rare, so even a low FPR makes most alarms false
	2. need FPR under about 1/100,000 per event
	3. false alarm rate is the real limit, not detection rate
26. **What does AUC mean?**
	1. area under ROC, 0.5 = random, 1 = perfect
	2. chance a random attack ranks above a random normal
27. **HIDS vs NIDS?**
	1. HIDS: one host, sees decrypted data, file and process info / uses host resources, delays
	2. NIDS: whole network segment / can't see inside encryption
28. **HIDS shim vs no shim?**
	1. shim: can prevent / more intrusive
	2. no shim: safe for host / detection only, less effective
