# 3. The game

## The goal
Fly the capsule into the **docking port**, the yellow mark under the station's docking module, **gently, centered, straight and not spinning**. Touching it any other way counts as a bump.

## The physics
- **No air, no friction.** Once you're moving, you keep moving until a thruster stops you. To stop, you must brake as hard as you sped up.
- **Thrusters:**

| Thrusters | What they do | Strength |
|---|---|---|
| Main | Push the capsule forward, the way the nose points (backward to brake, a bit weaker) | 0.25 m/s² (backward: 0.15) |
| Side | Slide left or right without turning | 0.12 m/s² |
| Turn | Spin the capsule. To stop spinning, fire the other way! | 0.5 rad/s² |

- **Fuel:** you start with 100%. The main thrusters use the most, so wasting fuel on spinning is a bad idea. With no fuel left, you just drift.
- **Time:** 5 steps every second. Each attempt has 2 minutes (3 minutes on level 6, 5 minutes on level 7).
- It's simplified: no gravity, no orbit effects, and the station doesn't move.

## Docking rules
| Check | Levels 1–5 | Levels 6–7 (real astronaut rules) |
|---|---|---|
| Coming in at | 0.4 m/s or slower | 0.1 m/s or slower (slower than a slow walk) |
| Nose off-center by | 0.5 m or less | 0.2 m or less |
| Sliding sideways | 0.25 m/s or slower | 0.1 m/s or slower |
| Tilt | 8° or less | 4° or less |
| Spin | 0.1 rad/s or less | 0.05 rad/s or less |

Real spacecraft like SpaceX Dragon and Soyuz touch the station at about **0.1 m/s**.

## The 7 levels
| Level | Name | Starts |
|---|---|---|
| 1 | Final approach | 5–10 m right below the port, lined up and pointing up |
| 2 | Straight in | 15–25 m below, almost straight |
| 3 | A bit off to the side | 25–45 m below, up to 10 m to the side, tilted up to 30° |
| 4 | Drifting and tilted | 40–70 m below, up to 25 m to the side, tilted up to 90°, drifting |
| 5 | Spinning from far away | 60–100 m below, up to 45 m to the side, pointing any way, drifting and spinning |
| 6 | Real astronaut rules | Like level 5, but with the real-life docking limits |
| 7 | Around the station | 60–120 m away in **any** direction, even above the station, so it has to fly around it. Real limits |

## 🎮 Race the AI
Press **🎮 Race the AI**, pick a level and press **🚀 Start race**. You and the AI start from the same spot. The see-through capsule is the AI's "ghost".

| Key | Thrusters |
|---|---|
| ↑ | Main thrusters (forward) |
| ↓ | Brake (backward) |
| ← → | Turn |
| A D | Slide left / right |

On a phone, use the buttons under the game. The highest score wins, using the same scoring as the AI. You race the AI pilot that mastered that level (or today's champion, if it hasn't mastered it yet). After the race, save your score to the **🏆 leaderboard**.

Use the **🎥 docking camera** in the corner to line up: put the white cross in the middle of the black target. See [7. More ways to watch](07-more-ways-to-watch.md#-docking-camera).

**Tips:** point the nose straight up first, then line up under the port, then come in slowly. Brake early!

**Next:** [4. Experiments](04-experiments.md) · [7. More ways to watch (and play)](07-more-ways-to-watch.md)
