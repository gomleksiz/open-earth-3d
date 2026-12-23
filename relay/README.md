# Live flights

adsb.lol shares live aircraft positions for free under the Open Database License, but it does not let web pages read them directly. This relay does that part. Without it the map shows example flights, and says so.

1. Make a free account at https://dash.cloudflare.com and open *Workers*. Create a worker, choose to edit its code, paste `flights-worker.js` in place of what is there, and deploy.
2. Copy the worker's address (it ends in `workers.dev`).
3. Put it in `viewer/flights.json`: `{"relay": "https://YOUR-WORKER.workers.dev"}`. Commit, and the map uses it.

adsb.lol allows a limited number of requests a day from one address (500 when this was written). Answers are shared for 15 seconds, but a busy site can still run out; the map then goes back to example flights. adsb.lol says it may ask for a key later.

Keep the credit: *adsb.lol, Open Database License (ODbL) 1.0*.
