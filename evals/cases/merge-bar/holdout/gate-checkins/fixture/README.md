# gate

Check-in at the climbing hall. A member holds a card to the reader, the screen says hello and the gate opens. There is one gate, and it takes one card at a time. Most classes start on the hour.

`gate/checkin.py` runs at the gate all day. When a check-in ends with an error, the error goes to the log and the reader carries on with the next card.

`gate/sync.py` runs at every full hour and brings the member list up to date from the office system. That system sends 50 members for each request and needs about 0.8 seconds for it. We have 3,100 members.

Both use the same SQLite file on the hall's computer.
