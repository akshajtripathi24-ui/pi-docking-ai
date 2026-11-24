# 2. How the AI learns

There's no list of right answers and no human showing it how to fly. The AI learns the same way living things adapted over millions of years: **trial, error and survival of the fittest.**

## The pilot's brain: a tiny neural network
Each AI pilot has a brain made of **neurons** connected by numbers called **weights**.

```
   8 SENSES            12 HIDDEN NEURONS          3 THRUSTERS
 left/right of port  ─┐                       ┌─ main thrusters
 below the port      ─┤                       │
 sideways speed      ─┤   each one adds up    ├─ side thrusters
 up/down speed       ─┼─► its inputs × their ─┤
 tilt (two numbers)  ─┤   weights, then        │
 spin                ─┤   squashes the total   └─ turn thrusters
 fuel                ─┘   to between -1 and 1
```

Five times a second, the pilot reads its 8 senses, the numbers flow through the brain, and out come 3 numbers between −1 and 1: how hard to fire each set of thrusters. A brain is just **147 weights**. A good pilot and a terrible one only differ in those numbers.

The **🧠 Inside the AI's brain** box on the page shows this network live, with neurons lighting up as it flies.

## Finding good weights: evolution
1. **Generation 1:** 60 pilots get completely random weights. They spin, drift away and crash.
2. **The test:** every pilot tries to dock from the same 4 starting spots, so it's fair.
3. **The score:** each attempt gets a score (see below). A pilot's score is its average.
4. **Survival:** the best 6 pilots go to the next generation unchanged. They're called the **elite**.
5. **Children:** the other 54 places go to children of the top third. A child's weights are mixed from two parents (or copied from one), then about **15% of them get a small random change**. That's a **mutation**.
6. **Repeat** thousands of times.

Most mutations make a pilot worse. A few make it a little better, and those pilots survive and have children. Small improvements pile up, generation after generation.

## The score: a trail of breadcrumbs
If the AI only got points for a perfect docking, it would never learn: random pilots never dock, so they'd all score 0 and evolution would have nothing to go on. So the score rewards **steps in the right direction**:

| What happened | Score |
|---|---|
| Never reached the port | Up to **65**: points for getting closer, and for ending up close, slow and upright |
| Touched the port, but too fast, off-center, tilted or spinning | **70 to 95**: more for each of the 5 checks that's closer to the limit, and the most for fixing the worst one |
| **Docked!** | **100**, plus up to 20 for fuel left and 10 for speed |
| Crashed into the station or flew away | Half of what it would have got |

## Levels: start easy
Learning everything at once is too hard, so it starts close and easy. When the best pilot docks all 4 times, **3 generations in a row**, it moves up a level. Teachers call this a *curriculum*. See [3. The game](03-the-game.md#the-6-levels) for the levels.

## Why the AI sometimes gets worse
The 4 starting spots are new every generation, so some generations are harder than others. And the score is an average, so a pilot can do great on 3 tries and terribly on 1. The charts wobble, but the trend goes up.

## Is this how real AI works?
Partly! Big AIs like chatbots learn with a different method called *gradient descent*, using huge amounts of data. Evolution like this is used in real research too, for robots, games and designing antennas, especially when there's no data to learn from. The neural network idea is the same, just millions of times bigger.

**Next:** [3. The game](03-the-game.md)
