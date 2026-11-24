# 6. Build log: problems we hit

Building something real always means hitting problems. Here's every problem that came up while building Pi Docking AI, what caused it, and how it was fixed. New problems get added as the project goes on.

## Part 1: Teaching the AI to dock

### 1. The first AI never docked once in 300 generations
**Problem:** The first version only gave points for getting close to the port and ending up slow. After 300 generations, not one pilot had docked.
**Cause:** Touching the port at the wrong speed counted as a crash, which gave fewer points than hovering nearby. So the pilots learned to hover close to the port and never touch it.
**Fix:** Touching the port now always scores more than hovering (70 to 95 points), and gentler, straighter touches score more. After this change, the first docking came at generation 170, and by generation 390 the best pilot docked 4 out of 4 times.
**Lesson:** An AI does exactly what you reward, not what you meant. Scientists call this *reward hacking*.

### 2. Every pilot learned to ram the station
**Problem:** In the next tests, the score got stuck at about 70 for 500 generations. Every pilot flew straight at the port at full speed and smashed into it.
**Cause:** The touch score multiplied the 5 checks (speed, centering, sideways speed, tilt and spin) together. When you're way too fast, slowing down a little barely changes the result of a multiplication, so there was no reason to try.
**Fix:** The touch score now uses the **average** of the 5 checks. Getting better at any one of them earns points, so evolution has a path from "ram it" to "dock gently".
**Lesson:** The AI needs a trail of small rewards to follow, not one big jump.

### 3. Picking the learning method
**Problem:** There are many ways to evolve an AI. We tested two: a **genetic algorithm** (a population of pilots, the best have children) and **evolution strategies** (one brain, nudged in the direction that works best).
**Result:** With the same scoring and time, the genetic algorithm learned all 4 levels in about 300 generations. Evolution strategies didn't dock once in 500. The genetic algorithm is also easier to explain, so it won.

### 4. It learned too fast
**Problem:** The genetic algorithm mastered all 4 levels in about 300 generations, roughly a minute on a fast computer. That's not much of a challenge.
**Fix:** Two expert levels were added (they're now levels 6 and 7). **Real astronaut rules:** touch the port at 0.1 m/s or slower, like real spacecraft. **Around the station:** start anywhere, even above the station, and fly around it to reach the port. In testing, "Around the station" took about 1,000 more generations.

### 5. Saving would wear out the SD card
**Problem:** The first version saved everything (the population, the history and every replay, about 3 MB) every 10 generations. On a Pi, that's about 3 GB of writing a day. SD cards wear out from too much writing.
**Fix:** The history gets one short line per generation in `data/history.csv`. The full save happens every 5 minutes, at every milestone, and when the program stops. That's about 60 MB a day.

### 6. "KeyError: 'history'" when loading the chart data
**Problem:** The page couldn't load the chart data.
**Cause:** The trainer had a function called `history()` and also a list called `history`. When the list was created, it replaced the function, so asking for the history crashed.
**Fix:** The function was renamed to `history_since()`.
**Lesson:** Give different things different names!

### 7. Stopping the program froze it
**Problem:** Stopping the program froze it. The next copy then failed to start with `OSError: [Errno 98] Address already in use`, because the frozen copy still had port 8090.
**Cause:** The stop code tried to shut down the helper processes while the training thread was still using them, so both waited for each other forever.
**Fix:** The stop code now saves in a separate thread, then tells the helpers to quit. Stopping takes under 2 seconds, and progress is saved.

### 8. Scary "Broken pipe" errors when stopping
**Problem:** After fix 7, stopping printed long `BrokenPipeError` messages from the helper processes. They were harmless, but looked alarming in the log.
**Cause:** The helpers were in the middle of a job when the main program quit, and they had nowhere to send their answer.
**Fix:** The helpers now quit quietly when told to stop.

### 9. Racing the AI has to be fair
**Problem:** In Race mode, you fly in the browser (JavaScript), but the AI flew on the Pi (Python). If the two physics engines were even slightly different, the race wouldn't be fair.
**Fix:** The JavaScript copy of the physics was tested against the Python one with 39 flights on all 7 levels, including dockings, bumps, crashes, flying away and running out of time. Results and scores matched exactly, and positions matched to 0.00000000000001 m (the tiny leftover is how computers round decimals).

### 10. The info box covered the game on phones
**Problem:** On a phone, the readings (distance, speed, tilt…) covered most of the game.
**Fix:** On small screens they're now shorter and in a smaller font.

### 11. The pause button showed a tiny square
**Problem:** The ⏸ symbol showed up as a small box.
**Fix:** It uses the emoji version (⏸️) now, which every phone and computer can show.

### 12. Sometimes it never learned at all
**Problem:** All the early tests used the same random "seed" (the starting point for the random numbers), and they all learned. Then the real trainer ran 620 generations without a single docking. Testing 6 different seeds showed the problem: 2 learned quickly (first docking by generation 51), but **3 got stuck ramming the port for 800 generations and never docked**.
**Cause:** Two things made the ramming trap hard to escape:
1. The thrusters ignored any command under 10%, to avoid tiny constant puffs. But even a 10% push from 10 m away arrives too fast, so "just push gently" never worked. The AI had to discover braking all at once, which is very unlikely by luck.
2. The touch score was an average of 5 checks. When 4 are perfect and only the speed is bad, slowing down barely raised the average.
**Fix:**
- Thrusters now accept any command, even a tiny one. (The page only draws flames for real pushes.)
- The touch score is now half the average and half the **worst** check, so fixing the worst problem earns the most.
- A new, easier **Level 1: Final approach** starts just 5–10 m below the port, perfectly lined up.

**Result:** All 6 test seeds docked, the first time between generation 8 and 42, and all of them mastered "Straight in".
**Lesson:** One lucky test isn't proof. Test with different random seeds!

## Part 2: Running it on the real Pi

### 13. It worked the first time
**Result:** Installed on a real Raspberry Pi 4 with no errors. In its first session, the AI worked its way up to level 6, real astronaut rules. Sometimes the best build log entry is "no problems"!

## Part 3: Better graphics and 6 new features (version 1.1)
Version 1.1 added realistic graphics (station, capsule, Earth, exhaust, docking animation), plus the swarm view, then vs now, the docking camera, the race leaderboard, phone alerts and sound effects. Nothing about training changed, so a Pi that's already training just keeps going after updating.

### 14. Racing the AI on an easy level, it ran out of time
**Problem:** After lots of practice on level 7, the newest AI pilot ran out of time when raced on level 2, 3 or 4. In testing, it timed out on level 3.
**Cause:** Level 7 gives 5 minutes, so the AI learned to fly slowly and carefully. Easier levels only give 2 minutes. AI scientists call this *forgetting*: practicing only one thing can make you worse at others.
**Fix:** Races and then vs now on an easier level now use **the pilot that mastered that level**, saved in the highlight reel. In testing, those pilots docked on levels 2, 3, 4, 5 and 6.

### 15. The docking camera said "PORT NOT IN VIEW" while docked
**Problem:** Right at the moment of docking, the camera lost the target.
**Cause:** The camera was at the very tip of the nose. The docking target's cross stands on a post in front of the port, so in the last half meter the cross was *behind* the camera.
**Fix:** The camera now sits 1.5 m back, inside the capsule, like real docking cameras do. At docking, the target fills the view with the cross in the middle.

### 16. The exhaust in the split screen used the wrong camera
**Problem:** In then vs now, both capsules' exhaust was drawn with one camera, so the puffs would have appeared in the wrong places. (This was caught by reading the code before testing.)
**Fix:** Each half of the screen now has its own exhaust and sparks.

### 17. The lens flare looked like dirt
**Problem:** Faint circles meant to look like a camera lens flare looked like gray smudges on the screen.
**Fix:** They were removed. The Sun's glow looks better without them.

### 18. On phones, "DOCKED!" was hidden behind the docking camera
**Fix:** On small screens, the banner now shows higher up.

### 19. Phone alerts couldn't be tested on the build computer
**Problem:** The computer used to build this can't reach ntfy.sh (the same as with the ISS tracker), so the alert gave `403 Forbidden`.
**Fix:** Everything else about alerts was tested, and the error shows clearly on the page. Use **Send a test** on the Pi to check the real thing.
