# Agreement with partners

- Every order is sent as an `order.placed` event.
- When a partner cannot be reached, we keep trying for 24 hours. The courier is closed for maintenance from 22:00 to 04:00 on Sundays and relies on this.
- A partner may get the same event twice and recognizes it by its id.
