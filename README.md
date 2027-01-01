# Lanternhold 燈塢

A snowbound town of 24 neighbours, and a house in it that's yours. It runs in a desktop browser.

**Play: https://lantern.oece-x.com**

![A winter night over the town](docs/night.jpg)

Nights last 18 hours and days last 6. Firewood, lamp oil and food run down in the cold, so everyone in town has a job: mining, logging, cooking, brewing, standing guard. You can take a job too, build up the fort, furnish your house, or go under it.

![Inside the north gate](docs/play.jpg)

## Run it on your computer

You need [Node.js](https://nodejs.org) 22 or newer. There is nothing to install and no build step.

```bash
LH_DATA=./data node net/server.mjs
```

Open http://127.0.0.1:8795 and create an account. It lives in `./data` on your computer and has nothing to do with the public site.

## Send a change

1. Fork the repository and make a branch.
2. Change something, then run the tests:

   ```bash
   node --test test/*.test.mjs
   ```

3. Open a pull request. Say what changed and add a screenshot if it's visible. The same tests run on every pull request.

Small, single-purpose pull requests get merged fastest. Good places to start: new lines for the neighbours (`web/js/ui/lifewords.js`), translations (`web/js/ui/i18n.js`), and anything that feels wrong when you play.

Ground rules:

- No new dependencies or build tools. `three.js` is the only library.
- Every player-facing string comes in English, Traditional Chinese and Simplified Chinese.
- Make your own art, sound and names. Don't bring in files, characters or names from other games.
- If you change a rule in `web/js/sim/`, add or update a test.

## Where things are

| Folder | What's in it |
|---|---|
| `web/js/sim/` | The rules of the world. Runs in a Worker and never touches the screen |
| `web/js/render/` | Drawing, with three.js (WebGPU, falling back to WebGL 2) |
| `web/js/ui/` | Panels, words, input |
| `web/js/link/` | Carries messages between the rules and the screen, and handles saves |
| `web/data/` | Map, prices, recipes, residents |
| `net/` | Accounts and cloud saves: `server.mjs` for your computer, `worker.mjs` for Cloudflare |
| `blend/` | Blender scripts that make every model |
| `test/` | Tests |

Code comments are in Traditional Chinese. Pull requests in English or Chinese are both fine.

---

## 中文

大雪封山的小鎮，二十四位鄰居，還有一間你自己的屋子。電腦瀏覽器打開就能玩：**https://lantern.oece-x.com**

**在自己電腦上跑**：裝好 Node.js 22 以上，執行 `LH_DATA=./data node net/server.mjs`，打開 http://127.0.0.1:8795 。不用安裝套件，也不用打包。

**想改東西**：fork 一份、開分支、改完跑 `node --test test/*.test.mjs`，再送 pull request，寫清楚改了什麼，看得到的改動附一張截圖。一次改一件事最快合併。

**規矩**：不加相依套件；玩家看得到的字要有英文、繁體、簡體三種；美術、聲音、名字都要自己做，不要帶入其他遊戲的素材、角色或名稱；改了 `web/js/sim/` 的規則要附測試。

素材來源見 [ASSETS.md](ASSETS.md)。
