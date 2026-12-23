# What our host gives us

- **Job queue.** The host calls `/jobs/<name>` with the data of the job. It makes 3 tries within 10 minutes and then drops the job. These numbers are the same on every plan, and jobs cannot be set for a later time.
- **Minute call.** The host calls `App.tick` once a minute and leaves out a call while the last one is still running.
