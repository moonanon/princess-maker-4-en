# Endings

**Spoilers:** this page lists every ending, who she can marry, how the war turns out and what leads to each.

Read from the game's own code (`GetEndingNo` and `af00` in the script file, and the stat table beside it), not from
guides. `tools/text/endings.py` prints the stat tests. The titles are this patch's names for the endings.

## How the ending is chosen

When the eight years are up, the game goes through the list below **in order** and plays the **first** ending whose
tests she passes. A daughter who could be both a general and a nun becomes a general.

One thing comes before the list: if Cube's Trust is 500 or more in the last month (before the 10th) and the talk with
Father (ending 7) does not happen instead, she tells Cube her feelings, and **Cube's bride** is certain.

### Reading the tests

- "400+" means at least 400. "Charm no higher than Pride" compares two of her stats.
- **Demon** is her demon heritage: the Netherworld raises it, and holy water lowers it. Most endings need 99 or less.
- **Trust** is kept for each person separately.
- Jobs count how many times she was scheduled for them. Class ranks count from 0, so rank 2 is the third.

## The list

1. **Peacemaker** (en39), she meets her mother and stops the war: Stamina 500+, Intellect 600+, Pride 420+, Morals 520+, Grace 350+, Sensitivity 400+, Fame 480+, Combat 400+, Sorcery 500+. Also: unmasked the Minister at the castle (late in the game, follow him), overheard Kreis and the Minister, followed the singing voice in the forest to its end, and wore a dress to the latest castle ball.
2. **Princess** (en05), she marries Prince Charles: Intellect 450+, Charm 500+, Pride 450+, Morals 500+, Grace 700+, Kindness 430+, Fame 500+, Demon 99 or less, Trust (Charles) 75+. Also: danced with the Prince at the castle ball (she has met Charles, wears a dress that fits, and his Trust is above 50).
3. **Hero** (en10), she slays the Demon King and vanishes: Stamina 600+, Intellect 500+, Pride 420+, Morals 520+, Grace 350+, Fame 480+, Combat 700+, Sorcery 600+, Demon 99 or less.
4. **Queen** (en17), the King gives her his throne: Intellect 480+, Charm 600+, Pride 500+, Morals 500+, Grace 720+, Fame 720+, Demon 99 or less.
5. **Demon Queen** (en02), she leads the demons against humankind: Stamina 420+, Intellect 480+, Charm 500+, Pride 500+, Sensitivity 400+, Combat 500+, Sorcery 600+, Demon 150+.
6. **Court sorceress** (en14): Stamina 300+, Intellect 620+, Pride 500+, Morals 500+, Grace 500+, Fame 500+, Sorcery 700+, Demon 99 or less.
7. **Father's bride** (en04): Intellect 420+, Charm 500+, Morals 350 or less, Grace 440+, Sensitivity 460+, Kindness 470+, Demon 99 or less, Trust (Father) 300+. Also: in the last month, before the 10th, she says she wants to stay, and you nod. Needs Father's Trust 150+ and no lower than Cube's, and Morals under 350.
8. **Knight** (en42), she serves beside Lise: Stamina 600+, Intellect 300+, Pride 400+, Morals 500+, Fame 500+, Combat 700+, Demon 99 or less, Sin 99 or less. Also: Trust (Lise) 150+; Combat class rank 2+.
9. **General** (en34): Stamina 600+, Intellect 500+, Pride 400+, Morals 400+, Fame 500+, Combat 700+, Demon 99 or less, Sin 99 or less.
10. **Valois's bride** (en01), she rules the Netherworld with him: Intellect 450+, Charm 380+, Pride 200+, Morals 120+, Grace 480+, Sensitivity 390+, Kindness 380+, Demon 150+, Trust (Valois) 75+.
11. **Bishop** (en30): Intellect 480+, Charm 200+, Pride 300+, Morals 750+, Grace 300+, Fame 480+, Demon 99 or less, Sin 1 or less. Also: worked at the church 5 times or more.
12. **Count's bride** (en18): Intellect 420+, Charm 500+, Morals 430+, Grace 680+, Kindness 400+, Fame 400+, Demon 99 or less.
13. **Minister** (en21): Intellect 600+, Charm 350+, Pride 400+, Morals 350+, Sensitivity 300+, Fame 450+, Demon 99 or less.
14. **Lee's bride** (en08), she marries the dragon: Stamina 400+, Charm 450+, Pride 300+, Sensitivity 400+, Combat 420+, Trust (Lee) 75+. Also: met the dragon in Dragon Valley, in the Netherworld.
15. **Boss of Dark Town** (en12): Stamina 400+, Intellect 300+, Pride 300+, Morals 99 or less, Combat 450+, Demon 99 or less, Sin 200+, Trust (Father) 49 or less. Also: worked at the shady tavern 3 times or more.
16. **The King's consort** (en25): Charm 480+, Pride no higher than Morals, Morals 299 or less, Grace 350+, Fame 400+, Demon 99 or less, Trust (Father) 124 or less.
17. **Judge** (en22): Intellect 520+, Charm no higher than Pride, Pride 500+, Morals 490+, Sensitivity no higher than Pride, Fame 300+, Demon 99 or less, Sin 150 or less.
18. **Magic shop** (en38), she runs it with Karen: Intellect 500+, Pride 300+, Morals 100+, Fame 300+, Sorcery 650+, Demon 99 or less. Also: Trust (Karen) 100+.
19. **Witch** (en15): Intellect 500+, Pride 300+, Morals 100+, Fame 300+, Sorcery 650+, Demon 99 or less.
20. **Cube's bride** (en07): Pride 300+, Sensitivity 500+, Kindness 500+, Demon 99 or less, Trust (Cube) 250+.
21. **Society lady** (en36), she shines beside Christina: Charm 400+, Pride 400+, Grace 600+, Kindness 200+, Fame 300+, Demon 99 or less. Also: Trust (Christina) 140+.
22. **Soldier's bride** (en19), she marries one of Father's men: Charm 300+, Pride 400+, Grace 600+, Kindness 200+, Fame 300+, Demon 99 or less.
23. **Treasury official** (en23): Intellect 490+, Pride 480+, Morals 300+, Sensitivity no higher than Pride, Fame 300+, Demon 99 or less.
24. **Kreis's bride** (en26): Intellect 300+, Charm 600+, Kindness 400+, Fame 300+, Demon 99 or less. Also: visited Kreis at the maid tavern in the eighth year.
25. **Off with Daratan** (en35), she leaves with the peddler for his money: Intellect 300+, Charm 450+, Morals 190 or less, Grace 300+, Fame 200+, Demon 99 or less, Sin 40+, Trust (Father) 150 or less. Also: 999 G or less, and she has asked Cube about Daratan (from the seventh year, Sin 50+).
26. **Art studio** (en37), she opens it with Marie: Intellect 500+, Pride 450+, Sensitivity 750+, Fame 500+, Demon 99 or less. Also: Trust (Marie) 140+; Art class rank 2+.
27. **Artist** (en31): Intellect 500+, Pride 450+, Sensitivity 750+, Fame 500+, Demon 99 or less. Also: Art class rank 2+.
28. **Songstress** (en27): Stamina 200+, Charm 600+, Pride no higher than Charm, Sensitivity 300+, Fame 300+, Demon 99 or less. Also: sang at the Harvest Festival in the seventh year (Stamina 150+, Charm 400+, Pride 300+, Sensitivity 150+, Fame 200+, Dance class rank 2+).
29. **Nun** (en29): Intellect 300+, Charm 200+, Morals 400+, Fame 100+, Demon 99 or less, Sin 50 or less. Also: worked at the church 3 times or more.
30. **Casino hustler** (en24): Intellect 400+, Charm 250+, Morals 99 or less, Demon 99 or less, Sin 260+, Trust (Father) 75 or less.
31. **Soldier** (en13), she is sent to the front: Stamina 300+, Pride 100+, Combat 350+, Demon 99 or less.
32. **Fortune teller** (en16): Intellect 300+, Sensitivity 300+, Sorcery 350+, Demon 99 or less.
33. **Maid tavern owner** (en28): Charm 400+, Morals no higher than Charm, Kindness 100+, Demon 99 or less. Also: worked at the maid tavern 3 times or more.
34. **Shady tavern hostess** (en20): Charm 300+, Pride 200+, Morals 200 or less, Grace 350+, Demon 99 or less, Sin 50+, Trust (Father) 99 or less. Also: worked at the shady tavern 3 times or more.
35. **Ordinary bride** (en32): Charm 200+, Kindness 400+, Demon 99 or less.
36. **Gone to the Netherworld** (en03), she leaves a letter: Demon 90+, Trust (Father) 299 or less.
37. **Odd jobs** (en33), she lives at home and works part-time: anyone left.

## After the credits

Some endings also show how the war ended. The first line that fits is used; endings not listed here have no epilogue.

| Ending | Epilogue |
| --- | --- |
| Peacemaker | A birthday reunion in the Netherworld |
| Princess | Morals 700+: the demons vanish. Otherwise: humans win |
| Hero | Humans win |
| Queen | Demon 50+: a negotiated peace. Otherwise: humans win |
| Demon Queen | Met her mother in the forest: demons win. Morals 600+: a negotiated peace. Sensitivity 700+: the demons vanish. Otherwise: endless war |
| General | Intellect 700+: a negotiated peace. Otherwise: endless war |
| Valois's bride | Met her mother in the forest: demons win. Morals above 150: a negotiated peace. Sensitivity 700+: the demons vanish. Otherwise: endless war |
| Minister | Demon 50+ and Morals 400+: a negotiated peace. Otherwise: humans win |
| Soldier, Gone to the Netherworld | Endless war |
