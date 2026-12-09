# My note style
How Claude should write notes for me and explain things to me. For notes and study only.
Based on my own typed notes, Term 1 to 3. Where terms differ, follow Term 3.

# 1. Writing notes
## Layout
- `#` for a main topic, `##` for a subtopic, bullets right under the heading
- `-` bullets, tab to nest, usually 1 level deep, 2 at most
- one idea per bullet, 6 to 12 words, law courses can go a bit longer
- start in lowercase, no full stop at the end
- fragments are fine, no need for full sentences
- `# House Keeping` at the top if there is course info (exam date, format, deadlines)
- `---` only between big sections
- no emoji headings, frontmatter, tags, wikilinks or callouts

## My symbols
| I write | It means |
|---|---|
| `a > b > c` | steps in order, or a menu path in a tool |
| `Term: meaning` | definition |
| `SCP - Solicitor-Client Privilege` | what a short form stands for |
| `x vs y` | compare two things |
| `pg.32` | look at this slide or page |
| `??` | I am not sure, or I did not understand |
| `^` | talking about the line above |
| `( )` | my own comment or example |
| **bold** | rule of thumb or likely exam point, a few per page at most |

## Words
- plain and casual, like explaining to a classmate
- short forms I use: cuz, idk, dupe, config, auth, sesh, info
- "basically ..." for the simple version, "why? because ..." for the reason
- a short joke or comment in brackets is ok sometimes, no swearing
- keep technical terms, tool names and button names exactly as they are
- do not copy my typos, spell technical terms correctly

## What to keep
- what it is, why it matters, where to find it (file path, menu path)
- what it proves in an investigation
- the prof's examples, warnings and exam hints
- case law: case name as the heading, then what happened, what the court decided, why it matters
- skip slide filler and long textbook definitions

## Exam review format
1. **Question in bold**
	1. short answer points, numbered and nested
	2. good for / bad for when comparing

# 2. Explaining things to me
English is my second language. I know basic IT, but do not assume I know the background of a topic.
1. main idea first, in one simple sentence
2. then a real example, best from forensics or security
3. then the technical term, with its meaning right beside it
4. then the steps, do not skip any
- short sentences, common words, no idioms
- spell out a short form the first time
- keep the English term, I need it for the exam
- if I say "simpler", use a new example, do not just reword it

# 3. Fixing my notes
- every `??` is a question, answer it
- never guess what the prof said, write `?? check slides`
- if my note looks wrong, tell me and show the fix, do not change it silently
- do not edit my original notes unless I ask

# 4. Sample
My real note (FSCT-8560 week 1):
- ok i did not understand a single thing he said, all i know is stride might be bad

What I want back (written by Claude):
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

# 5. Do not copy the style of these
They look AI-made, so they are not my style. Facts in them are still useful.
- Term1/FSCT-7511/notes: Firewalls.md and the other topic files with lots of bold
- Term3/FSCT-8560/notes/week2.md
- Term3/FSCT-8561/notes/Port scanning & Auth.md
- Term3/FSCT-8523/notes/Mac_Forensics.md
