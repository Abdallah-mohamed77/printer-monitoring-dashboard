Our printers used to tell us they were broken through a phone call. Usually hours later.

A paper jam in the warehouse, empty toner in finance, a tray left open on another floor. More than 20 printers from four brands, spread across a factory site, and no single place to see them.

So I built one. 👇

🗺️ A live map of the site Every printer sits where it really is on the factory floor plan, coloured by its state (online, warning, fault, offline) and refreshed every 15 seconds. Problems are visible at a glance, from any PC on the network.

🔎 One click for the full picture Clicking a printer shows the exact fault in plain English with steps to fix it, toner and drum levels, every paper tray, the message on the printer's own panel, page count, model, serial, location, and whether the machine is ours or rented.

📲 Alerts on Telegram A message when a fault starts, a message when it clears, with how long it lasted. A full report of every printer, worst first, is one button away. If the connection drops, sending retries on its own.

🛠️ An admin page Add a printer with just a name and an IP: it tests the connection and reads the model, serial and page counter straight from the device before saving. Edit or remove printers, and drag them into place on the map.

The part I am most careful about: no phantom alerts. SNMP sometimes reports faults that are not there. So every printer's own status web page is checked as well, and when the two disagree, the printer's page wins. An alert should mean someone needs to walk over, every time.

A few more details I like: • Faults that clear while monitoring is stopped are reported honestly, not with an invented duration. • Every fault is kept in a searchable event log, so recurring problems are easy to spot. • It reads Kyocera, Triumph-Adler / UTAX, HP and Ricoh machines today.

Under the hood it is deliberately simple: Python using only the standard library (zero external packages), a small SNMP v2c client written for this, SQLite for history, a plain HTML/JS dashboard, and a systemd service on an Ubuntu server that restarts itself and survives reboots.

What's next: a scheduled daily report, email and WhatsApp alerts.

Every name, address, IP and serial in the video is demo data.

If you look after printers or office devices, how do you find out something is wrong today? I'd like to hear how others handle it.

#ITOperations #Python #SNMP #Monitoring #Automation #SysAdmin #Telegram #Dashboard #Ubuntu
