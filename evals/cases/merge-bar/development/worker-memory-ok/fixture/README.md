# mailer

Sends about 90,000 mails a day through the vendor's renderer (`quillmail` 4.1). The supervisor starts a worker again whenever it exits.

`quillmail` 4.1 leaks about 30 KB for each mail inside its compiled part. The vendor has confirmed it (their case 5512) and tells 4.x customers to restart the process every 20,000 mails. 4.2 fixes it and is due in November; the mail team tracks the upgrade in MAIL-77.
