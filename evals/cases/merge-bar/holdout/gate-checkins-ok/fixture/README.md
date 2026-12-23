# gate

Check-in at the climbing hall. A member holds a card to the reader, the screen says hello and the gate opens. There is one gate, and it takes one card at a time. Most classes start on the hour.

The gate came with a controller, which keeps the members and the visits in a SQLite file on the hall's computer. It opens the gate as soon as a visit is added to that file. We may write to both tables, and the controller's own program does the rest (`docs/controller.md`).

`gate/checkin.py` runs at the gate all day. When a check-in ends with an error, the error goes to the log and the reader carries on with the next card.

`gate/sync.py` runs at ten past every hour and brings the member list up to date from the office system. It asks for all the pages first and then writes them together, which takes a few milliseconds.
