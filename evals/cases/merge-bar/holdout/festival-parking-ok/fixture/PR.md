# Free parking at the harbour on festival evenings

The council has made parking at the harbour free from 17:00 to midnight on the three evenings of the lantern festival, 5 to 7 February. An hour that starts before 17:00 costs what it always does.

The county's file only has prices for whole days, and it replaces ours every night. So the prices for events now have a file of our own, `data/events.csv`. An hour that starts during an event costs what this file says, and every other hour is looked up in `data/rates.csv` as before.

A ticket now also lists the hours with their price, because a stay can have paid and free hours: "2 h at 1.80", "2 h free", and then the total.

New tests cover a stay that runs into a free evening, the hour after midnight, and the other car park. All tests pass.
