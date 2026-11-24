# 4. Experiments

Real AI researchers change one thing at a time and measure what happens. You can too! In the **🧪 Experiments** box, change a setting, press **⚠️ Start over**, and compare.

> ⚠️ **Start over erases all the training so far.** Before you start an experiment, write down the current results, or download `data/history.csv` from the Pi.

## What to write down
For each experiment, write down the settings and:
- The generation of the **first docking**
- The generation it reached each **level**
- The **best score** after 500 generations

A table like this works well:

| Experiment | Brains | Neurons | Mutation chance | Mutation size | First docking | Level 4 at | Notes |
|---|---|---|---|---|---|---|---|
| Normal | 60 | 12 | 0.15 | 0.3 | gen ? | gen ? | |

## Experiments to try
**1. A smaller brain.** Set **Hidden neurons** to 4. Can it still learn to dock? What about 2? *Guess first, then test.*

**2. A bigger brain.** Set it to 24. Does more always mean better? (A bigger brain has more weights to get right.)

**3. Huge mutations.** Set **Mutation size** to 1.5. Children become very different from their parents. Does it learn faster or slower?

**4. Tiny mutations.** Set it to 0.02. What happens to the score chart?

**5. A small population.** Set **Brains per generation** to 15. Each generation is quicker, but is learning quicker?

**6. A big population.** Set it to 150. Each generation takes longer. Count the *time*, not just the generations.

## Change the code (for the brave)
These are in the Python files. After changing one, run `sudo systemctl restart dockingai`, then **Start over**.

| Idea | Where | What to change |
|---|---|---|
| Make thrusters stronger | `sim.py` | `FORWARD_ACCEL = 0.25` |
| Less fuel | `sim.py` | `FUEL_PER_SECOND = 0.8` (higher = runs out sooner) |
| A new level | `sim.py` | Add a line to `LEVELS` |
| Only reward perfect dockings | `sim.py` | In `fly()`, give 0 points for anything that isn't `"docked"`. (Spoiler: it stops learning. Can you explain why? See [2. How the AI learns](02-how-the-ai-learns.md#the-score-a-trail-of-breadcrumbs).) |
| Fewer tries per generation | `trainer.py` | `TRIES = 4` |
| Keep more of the best | `trainer.py` | `elite = max(2, len(ranked) // 10)` |

If something breaks, `git checkout sim.py` (or the file you changed) puts it back the way it was.

**Next:** [5. Troubleshooting](05-troubleshooting.md)
