# 7. More ways to watch (and play)

## 🐝 Swarm
Press **🐝 Swarm** above the game to watch **every pilot of the newest generation** fly at once, all from the same starting spot. While they fly they're white; at the end they turn **green** (docked), **yellow** (hit the port too hard), **red** (crashed) or **gray** (missed).

Switch to **Random brains (like generation 1)** and press **▶ Fly the swarm** again to compare. Random brains go everywhere. The trained swarm flies like a flock of birds, because evolution made them all good at the same thing.

![The swarm](images/swarm.jpg)

## 🆚 Then vs now
Split screen: **generation 1's best pilot** on the left and the **champion** on the right, from the same starting spot, under the same rules. Press **🎬 New start** for another try, and pick any level. For levels it has already mastered, the right side shows the pilot that mastered that level.

![Then vs now](images/then.jpg)

## 🎥 Docking camera
The box in the bottom-right corner shows what a camera inside the capsule's nose sees, like the cameras real astronauts use to dock:
- The **green crosshair** is the middle of the camera.
- The **black circle** is the target plate on the docking port.
- The **white cross** stands on a short post in front of the plate.

**When the white cross is in the middle of the black circle, and both are in the middle of the crosshair, you're lined up perfectly.** If the cross slides off the plate, you're off to the side. If everything slides off the crosshair, you're tilted. The numbers at the bottom are the range (R) and how fast you're coming in (V). They turn green when V is slow enough.

It's a 2D game, so the camera only shows left and right, not up and down. Turn it off with **🎥 Docking camera: on**.

![The docking camera](images/race.jpg)

## 🏆 Race leaderboard
After a race, type your name and press **🏆 Save to the leaderboard**. The top 10 scores for each level are saved on the Pi, so everyone who opens the page sees them. Challenge your family! **Use nicknames if you show it in a video.**

## 📱 Phone alerts
Your phone buzzes when the AI docks for the first time, at every level-up, and when it masters every level:
1. Install the free **ntfy** app (the same one as the ISS tracker).
2. In the **📱 Phone alerts** box, press **Copy** next to the topic. In ntfy, tap **+** and paste it.
3. Press **Send a test**.

Want all your Pi's alerts in one place? Type your ISS tracker's topic in the box and press **Save**.

## 🔊 Sound effects
Press **🔇 Sound off** at the top to turn sound on. You'll hear:
- the thrusters hissing and rumbling
- a **clunk** when it docks
- a crash
- a chime when the AI reaches a milestone while you're watching
- in Race mode, **warning beeps** when you're close to the port and coming in too fast

All the sounds are made by code. There are no sound files! Browsers only allow sound after you've clicked on the page once.

**Next:** back to the [README](../README.md)
