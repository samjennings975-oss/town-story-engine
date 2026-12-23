"""The words of the long video "Why Anything Is Conserved", in order: (id, words, seconds of pause after them). The long pauses are
where the pictures and the music play alone, and where the chapter cards go."""
SCRIPT = [
    # The light that faded
    ("a1", "There is light all around you that you can't see. It set off more than thirteen billion years ago, soon after the universe began.", 0.6),
    ("a2", "Right now, there are about four hundred pieces of it in every cubic centimetre of space.", 0.6),
    ("a3", "And since it set off, each piece has lost more than ninety-nine point nine per cent of its energy.", 0.6),
    ("a4", "Nothing soaked it up. Nothing stole it. The energy is just gone.", 0.6),
    ("a5", "At school, you're told that can't happen. Energy is never made and never destroyed.", 7),
    ("a6", "So where did it go? To answer that, we need to ask something nobody asks at school. Why is energy conserved in the first place?", 4.6),
    # How to build a free energy machine
    ("b1", "Drop a ball. It speeds up as it falls. It trades height for speed.", 0.6),
    ("b2", "At every moment, the two add up to the same number. That's all conserved means. A number that refuses to change.", 0.6),
    ("b3", "For centuries, people tried to beat that number, with wheels that would turn forever. By seventeen seventy-five, the Paris Academy of Sciences had seen enough. It stopped looking at them.", 0.6),
    ("b4", "But there is a way to win. You'd just need gravity to change.", 0.6),
    ("b5", "Imagine gravity was ten per cent weaker every night. At midnight, lift a one tonne weight up a hundred metre tower. It's cheap. At noon, let it fall. You get back more than you paid.", 7),
    ("b6", "You'd gain about enough each day to charge a phone. For free. Forever.", 0.6),
    ("b7", "It doesn't work, for one reason. Gravity tonight is the same as gravity at noon. The number stays fixed because the rules stay fixed. Hold on to that thought, because it's the whole secret.", 4.6),
    # The same, and the same again
    ("c1", "A symmetry is a change that leaves something looking exactly the same. Turn a square by a quarter, and you can't tell.", 0.6),
    ("c2", "Turn it by a tiny bit, and you can. But a circle is different. You can turn a circle by any amount at all, however small. That's a smooth symmetry, and it's the kind that matters here.", 0.6),
    ("c3", "Now forget shapes. The laws of physics have symmetries too.", 0.6),
    ("c4", "Do an experiment here, then do it again over there. You get the same result.", 0.6),
    ("c5", "Do it facing another way. The same result. Do it tomorrow. The same result.", 0.6),
    ("c6", "We can check a very long way back. In Africa, at a place called Oklo, uranium once ran as a natural nuclear reactor, nearly two billion years ago. What it left behind shows no sign that the strength of electricity has changed since. If it moved at all, it was by less than one part in ten million.", 6),
    ("c7", "Slide, turn, wait. Three smooth symmetries. And each one is secretly holding a number still.", 4.6),
    # Slide
    ("d1", "Start with slide. Picture two electric charges floating in empty space, pushing each other apart.", 0.6),
    ("d2", "The push depends only on the gap between them. It can't depend on where they are, because empty space has no special places.", 0.6),
    ("d3", "So the pushes must match exactly. If they didn't, the pair would speed off on its own, for no reason, in empty space.", 0.6),
    ("d4", "Whatever one gains, the other loses. Add up the motion, and the total never changes. We call that number momentum.", 7),
    ("d5", "And if space isn't the same everywhere? Put a ball on a hill. Now here and there are different, and the ball's momentum changes. Break the symmetry, and you lose the number.", 4.6),
    # Turn
    ("e1", "Now turn. Space has no special direction either. The number that comes from that is spin. The proper name is angular momentum.", 0.6),
    ("e2", "A planet close to its sun moves fast. Far away, it moves slowly. But the line between them sweeps out the same area every day. That's its spin, staying fixed.", 0.6),
    ("e3", "Now take a ball the size of the Sun, turning once a month. Squeeze it down to the size of a city, and let no spin escape. It has to turn more than a thousand times every second.", 8),
    ("e4", "Even our own planet is trading spin. The tides are slowly braking the Earth, and the Moon picks up what the Earth loses. So every year, the Moon drifts nearly four centimetres further away.", 4.6),
    # The path nature picks
    ("f1", "So there's a pattern. But why should a symmetry hold a number still? In nineteen eighteen, a mathematician called Emmy Noether proved it.", 0.6),
    ("f2", "When she did it, she had no salary. The rules didn't let a woman teach, so her lectures were announced under a man's name.", 0.6),
    ("f3", "To see her idea, throw a ball. It could have taken any path. Why this one?", 0.6),
    ("f4", "Physicists found a way to give every path a score. At each moment, take the energy of movement, subtract the energy of height, and add it all up. The score is called the action.", 0.6),
    ("f5", "And the real path is special. Nudge it a little, and the score barely moves. It's like standing at the bottom of a valley, where one small step doesn't change your height.", 8),
    ("f6", "That works for balls, planets, light and electricity. Nearly all of physics can be written this way.", 4.6),
    # The proof
    ("g1", "Now here is Noether's move. Take the whole path, and slide it sideways.", 0.6),
    ("g2", "Space is the same over there. So the score can't change. Not even a little.", 0.6),
    ("g3", "But look at what a slide is made of. You nudged the middle of the path, and you moved its two ends.", 0.6),
    ("g4", "Nudging the middle costs nothing, because this is nature's path. So all that's left is the ends. And they have to cancel.", 5),
    ("g5", "Work out what's sitting at each end, and it's the momentum. The momentum at the start is the momentum at the finish. And you can choose any start and any finish.", 0.6),
    ("g6", "So it never changes. That's the proof.", 0.6),
    ("g7", "Turn the path instead of sliding it, and you get spin. And shift it in time, start it a moment later, and the number you get is energy.", 0.6),
    ("g8", "Energy is conserved because the laws of physics are the same today as they were yesterday.", 12.5),
    # The missing energy
    ("h1", "That idea has been tested hard. In the nineteen twenties, atoms seemed to be cheating.", 0.6),
    ("h2", "Some of them spit out an electron, and energy goes missing. A different amount each time. Niels Bohr, one of the greatest physicists alive, wondered if energy wasn't conserved after all.", 0.6),
    ("h3", "In nineteen thirty, Wolfgang Pauli made a different bet. The energy wasn't gone. Something invisible was carrying it away.", 0.6),
    ("h4", "It took twenty-six years to catch one. Next to a nuclear reactor, with trillions of them pouring through every square centimetre each second, the detector caught about three an hour.", 6),
    ("h5", "It's called the neutrino.", 4.6),
    # The hidden dial
    ("i1", "There are symmetries you could never see by looking. In quantum physics, every electron acts as if it carries a little dial.", 0.6),
    ("i2", "Turn every dial in the universe by the same amount, and no experiment could ever tell.", 0.6),
    ("i3", "That's a smooth symmetry. So by Noether's rule, there must be a number that never changes. It's electric charge.", 0.6),
    ("i4", "It's why an electron can't simply fade into a flash of light. Scientists watched a huge tank underground for four hundred and eight days, and found no sign of it. If electrons do die, they last on average at least sixty-six billion billion billion years.", 10.5),
    # Where the energy went
    ("j1", "So, back to that ancient light.", 0.6),
    ("j2", "Energy is conserved if time has a symmetry. If the universe today is the same stage as the universe yesterday.", 0.6),
    ("j3", "But it isn't. Space is stretching. Since that light set off, it has grown about eleven hundred times in every direction.", 8),
    ("j4", "On that scale, the symmetry is broken. So the promise is broken too. Nothing says the total has to stay the same.", 0.6),
    ("j5", "Physicists still argue about how to say it. Some say energy isn't conserved. Others say that for a whole universe, the total has no clear meaning. But nobody has to go looking for a thief.", 0.6),
    ("j6", "And this is close to the very puzzle Noether was asked about. Einstein had a new theory of gravity, and energy in it looked wrong. She found the reason, and it turned out to explain every one of these numbers.", 0.6),
    ("j7", "Here on Earth, nothing is lost. The ball still trades height for speed, and the number still holds.", 0.6),
    ("j8", "It was never a rule that somebody wrote down. It's what you get when here is like there, and today is like tomorrow.", 9),
]
