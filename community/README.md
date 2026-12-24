# Community photos

Visitors can share a photo with everyone. **Nothing appears before you approve it.** The map cannot store uploads by itself, so this uses a small free Cloudflare service: `community-worker.js` and a D1 database. As long as `viewer/community.json` holds no address, sharing is off and the map does not show it.

## Set it up

Cloudflare moves its buttons now and then, so names can differ a little.

1. Sign in at https://dash.cloudflare.com (a free account).
2. **Database.** Open *Storage & Databases*, then *D1*. Press *Create database*, name it `open-earth-photos`. The tables make themselves.
3. **Worker.** Open *Workers & Pages* and create a worker named `open-earth-photos`. Choose *Edit code*, replace everything with `community-worker.js`, and press *Deploy*.
4. **Connect them.** On the worker, open *Settings* (or *Bindings*), add a binding, choose *D1 database*, variable name `DB`, and pick `open-earth-photos`.
5. **Password.** In the worker's settings, under *Variables and Secrets*, add one of type *Secret* named `ADMIN_PASSWORD`. Use 12 characters or more that you use nowhere else. Never put it in this repository, a chat or an issue.
6. If your map is not at `https://gomleksiz.github.io`, add a normal variable `SITES` with your address, such as `https://example.com`.
7. Open `https://YOUR-WORKER.workers.dev/admin` and type the password. You should see *Approve photos*.
8. Read `viewer/privacy.html`. It is a draft: have someone who knows the rules on photos and privacy in your country read it before you open sharing.
9. Put the address in `viewer/community.json`: `{"url": "https://YOUR-WORKER.workers.dev"}` and commit.

## Every day

Open `/admin`. Reported photos come first; they are already hidden. Then come new ones. Look for faces without permission, licence plates, names, house numbers, rude or dangerous things, and photos that do not fit the place. If you are not sure, delete it. *Switch sharing off* stops new photos at once.

## Rules built in

- Faces and licence plates are found and hidden in the visitor's browser before sending; the visitor can hide more by hand. Plates always stay hidden. A face shows only after the sender taps it and confirms that the person (for a child, a parent) gave permission. The approval page then says so.
- Hidden notes in the file (place, time, phone) are removed, in the browser and again by the service.
- Inside photos and 3D model files cannot be shared.
- Every sender chooses the exact place or about 100 m off.
- An approved photo shows only when its place has enough approved photos within about 45 m (3 at first; change it on `/admin`, 1 shows each photo at once). Each photo stays its own 3D piece; they are not melted into one model.
- One report hides a photo until you look. If you show it again, it takes three, except for "it shows me" and "it shows my home", which always hide it.
- The sender can take a photo back with *Stop sharing*.
- 10 photos and 10 reports a day per visitor, 200 waiting, 850 in all (the free database holds 500 MB). Visitor addresses are never stored, only a code that changes daily.
- Photos are given away under CC0, so that anyone can use and sell them.

## Tests

`tests/communitytest.mjs` checks the service, `tests/sharetest.js` the whole way from a photo to another visitor. Both run on your own computer with `npm i miniflare@4`.
