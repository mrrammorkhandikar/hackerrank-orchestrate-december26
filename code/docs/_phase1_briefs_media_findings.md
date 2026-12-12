# Phase 1 — Campaign briefs & media inventory

Analysis date: 2026-12-12. Source: `dataset/campaign_briefs/` (30 files), `dataset/media/`, read-only SQLite (`ads.sqlite`, `delivery_report.sqlite`, `video_segment_metrics.sqlite`). Dataset files were not modified.

---

## Task A — Campaign briefs

### Shared document structure (all 30 briefs)

Every brief uses the same markdown skeleton:

| Section | Typical content |
|---------|-----------------|
| Title (`# Brand · …`) | Human brand name + campaign tagline |
| `Campaign ID` | `campaign_XX` (01–30, not aligned with filename sort order) |
| `What the campaign is about` | Objective, audience, geo/eligibility, sometimes channel or promo mechanics |
| `Success criteria` | **Primary metric** + **Qualifying outcome** (no separate “secondary constraint” field) |
| `Budget` | **Total budget**, **Testing allowance** (~50% of total), **Decision deadline** relative to reporting cutoff |

None of the briefs define **secondary metric limits** (e.g. return caps). Those appear per scored request in `marketing_requests.csv` / `secondary_reports.sqlite` and must be joined at runtime by `case_id` / `campaign_id`.

### Shared patterns

- **Primary metric families**
  - **Cost per outcome** (27 campaigns): CPA-style ratios on a single qualifying event (orders, installs, downloads, demos, claims, etc.).
  - **Net contribution after returns and ad spend** (2): Barnes & Noble (`campaign_11`), Bose (`campaign_26`).
  - **Net fulfilled units within budget** (1): Target (`campaign_02`).
- **Testing allowance**: Typically **50%** of total budget (exact halves are common; a few are slightly below 50%, e.g. Amul 220/450, Renault 420/810, LinkedIn 250/510).
- **Decision deadline**: Always anchored to **“reporting cutoff”** (`as_of` in requests), expressed as **48h / 72h / 2–4 days**, often plus a **business gate** (promotion end, stock refresh, settlement/returns, verification window).
- **Qualifying outcomes**: One concise rule per campaign; many mention **deduplication** (per household, per person, per order ID) and **fulfillment/retention** after returns or cancellation.
- **Eligibility / geo**: Embedded in the “about” paragraph (metros, states, ZIP/pin codes, UK regions, time zones)—not a structured field.
- **Zero-outcome reporting** (explicit in primary metric text): **AT&T** (`campaign_06`), **Cadbury** (`campaign_04`), **Postman** (`campaign_05`) — report spend and zero outcomes; leave ratio blank.

### Campaign-specific rules (must load per `campaign_id`)

| Topic | Campaigns with non-default detail |
|-------|-------------------------------------|
| Attribution / measurement windows | **Starbucks** (`campaign_03`): 24h install, 48h first in-app order; cohort settlement. **AT&T**: 7-day line activation. **Postman**: 48h download after click. |
| Hard calendar cutoff | **Cadbury** (`campaign_04`): promotion closes **23:59 UK, 20 Dec 2026**; poster QR flow. |
| Sandbox / test mode | **Stripe** (`campaign_23`): Payment Link **test mode**. **LinkedIn** (`campaign_28`): Campaign Manager **sandbox**. |
| Exercise / verification | **Cursor**, **GitHub**, **Lovable**, **Fanout**: “exercise” repos, workflows, or channels with verification. |
| In-store / OOH | **Amul** (`campaign_16`): in-store purchase + **synthetic receipt** + campaign code. **Renault** (`campaign_17`): dealer test drive. |
| Product / SKU specificity | Named products (Monarch IV, Fold8, Coastal Collection, Creme Bars, Stack Leatherette, etc.) tied to outcome definitions. |
| Value / unit economics | **Target** brief: net units; **per-case** signed contribution per ad appears in `marketing_requests` questions, not in the static brief. |

### `campaign_id` → brief filename

| campaign_id | Brief file |
|-------------|------------|
| campaign_01 | `ikea.md` |
| campaign_02 | `target.md` |
| campaign_03 | `starbucks.md` |
| campaign_04 | `cadbury.md` |
| campaign_05 | `postman.md` |
| campaign_06 | `att.md` |
| campaign_07 | `dailyobjects.md` |
| campaign_08 | `apple.md` |
| campaign_09 | `samsung.md` |
| campaign_10 | `nvidia.md` |
| campaign_11 | `barnes-and-noble.md` |
| campaign_12 | `ramp.md` |
| campaign_13 | `fanout.md` |
| campaign_14 | `draftkings.md` |
| campaign_15 | `red-bull.md` |
| campaign_16 | `amul.md` |
| campaign_17 | `renault.md` |
| campaign_18 | `amazon.md` |
| campaign_19 | `flipkart.md` |
| campaign_20 | `nike.md` |
| campaign_21 | `puma.md` |
| campaign_22 | `chagee.md` |
| campaign_23 | `stripe.md` |
| campaign_24 | `lovable.md` |
| campaign_25 | `jbl.md` |
| campaign_26 | `bose.md` |
| campaign_27 | `hersheys.md` |
| campaign_28 | `linkedin.md` |
| campaign_29 | `cursor.md` |
| campaign_30 | `github.md` |

### Per-campaign extract (condensed)

| ID | Brand | Objective (short) | Audience / markets | Primary metric | Qualifying outcome (short) | Total USD | Test USD | Decision deadline |
|----|-------|-------------------|---------------------|----------------|---------------------------|-----------|----------|-------------------|
| 01 | IKEA | Free wall-anchoring kit | Adults, NYC & Chicago; eligible IKEA dresser owners | CPA kit request | One confirmed eligible kit request | 600 | 300 | 72h of cutoff |
| 02 | Target | Sell Apple gifts at Target | Twin Cities & Chicago; holiday delivery | Net fulfilled units (in budget) | One fulfilled featured Apple unit net of returns | 650 | 320 | 72h or sooner if gift window closes |
| 03 | Starbucks | First app install → first order | iPhone adults, Seattle & Boston | CPA first fulfilled in-app order (new install) | Click → install ≤24h → first paid fulfilled order ≤48h | 580 | 280 | 48h of cutoff |
| 04 | Cadbury | Free Secret Santa bar via poster QR | UK adults, London & West Midlands | CPA confirmed gift claim | One confirmed free-gift claim | 640 | 320 | 48h; before 20 Dec 2026 23:59 UK close |
| 05 | Postman | API sprawl guide download | US & Canada platform/API leaders | CPA confirmed download | First qualifying download ≤48h; PDF confirmed | 560 | 280 | 72h of cutoff |
| 06 | AT&T | 4-line household switch | DFW & Houston; 4 unlocked phones | CPA 4 active lines / household | 4 lines active ≤7d of click; transfers complete | 700 | 350 | 4 days of cutoff |
| 07 | DailyObjects | Stack Leatherette cases | Mumbai & Delhi NCR pin codes | CPA retained case order | Paid fulfilled order after returns/cancels | 460 | 230 | 48h; before stock refresh |
| 08 | Apple | Trade-in estimate | CA & NY; eligible iPhone/Android | CPA eligible trade-in estimate | First completed estimate for supported device | 780 | 390 | 4 days; before trade-in value change |
| 09 | Samsung | Galaxy Z Fold8 switch | CA & TX ZIPs; brand switchers | CPA retained Fold8 order | One retained Fold8 order per household | 620 | 310 | 3 days; before promo change |
| 10 | NVIDIA | DGX AI factory guide download | US Northeast & West Coast infra leaders | CPA confirmed guide download | First confirmed guide delivery after click | 800 | 400 | 3 days of cutoff |
| 11 | Barnes & Noble | Calico Critters playsets | US NE & Midwest gift shoppers | Net contribution after returns & spend | Fulfilled eligible playset order post-return window | 440 | 220 | 3 days; before last gift-delivery date |
| 12 | Ramp | Attend AI-spend demo | NE & West Coast finance/ops | CPA attended qualified demo | One attended demo per qualifying company | 770 | 380 | 4 days after attendance settles |
| 13 | Fanout | First cross-post on 2 channels | US Eastern & Pacific SMB marketing | CPA first confirmed cross-post | Published on both assigned test channels | 560 | 280 | 3 days after posts settle |
| 14 | DraftKings | First app open | US football fans in exercise areas | CPA eligible first app open | Attributed first open after new install | 600 | 300 | 2 days; before game window |
| 15 | Red Bull | Festive multipack | UK adults, London & West Midlands retailers | CPA verified multipack order | One fulfilled featured pack order | 720 | 360 | 3 days; before holiday fulfillment close |
| 16 | Amul | Drive parlour visits → purchase | Parbhani & Nashik shoppers | CPA verified in-store purchase | Paid purchase with synthetic receipt / code | 450 | 220 | 2 days; before weekend promo |
| 17 | Renault | Kangoo E-Tech test drive | London & West Midlands small fleets | CPA attended test drive | One attended drive per eligible business | 810 | 420 | 4 days; before next dealer release |
| 18 | Amazon | First Amazon Grocery order | New grocery shoppers; Atlanta & Chicago ZIPs | CPA fulfilled first grocery order | One fulfilled first grocery order | 640 | 320 | 4 days after orders settle |
| 19 | Flipkart | First app order | New shoppers Hyderabad & Pune | CPA completed first app order | First paid delivered app order after click | 670 | 330 | 3 days; before offer change |
| 20 | Nike | Air Monarch IV sales | Adults CA & NY | CPA retained Monarch order | Paid fulfilled retained after return window | 540 | 270 | 3 days; settled returns |
| 21 | PUMA | First PUMA app order | CO & TX mobile shoppers, no prior app order | CPA fulfilled first app order | Fulfilled first order after new install | 740 | 370 | 4 days; before drop expires |
| 22 | CHAGEE | Tiramisu tea drinks | LA & Orange County pickup range | CPA fulfilled featured drink | One fulfilled featured drink order (dedupe by order ID) | 480 | 240 | 2 days; before pickup promo |
| 23 | Stripe | First Payment Link test checkout | US Eastern & Pacific SMB merchants | CPA completed test checkout | First completed test checkout on assigned link | 620 | 310 | 3 days; settled test events |
| 24 | Lovable | First published project | NE & West Coast first-time builders | CPA verified first publish | Verified URL/workflow first publish | 600 | 300 | 3 days after project checks |
| 25 | JBL | Soundgear Clips | Adults CA & FL | CPA retained Clips order | Fulfilled order after return window | 570 | 280 | 3 days; before stock refresh |
| 26 | Bose | Coastal Collection | NY & MA; limited stock | Net contribution after returns & spend | Fulfilled featured SKU net returns | 690 | 340 | 3 days; before stock allocation |
| 27 | Hershey's | Creme Bars | US NE & Midwest ZIPs | CPA retained Creme Bar order | Fulfilled order with featured bar post-returns | 620 | 310 | 4 days; before retailer promo |
| 28 | LinkedIn | First sandbox ad campaign | TX & NY B2B at eligible orgs | CPA verified first publish | First campaign published in sandbox | 510 | 250 | 3 days after publish settles |
| 29 | Cursor | First agent-change review | NE & West Coast developers | CPA first verified review | Review submitted; change passes exercise tests | 660 | 330 | 3 days after verification window |
| 30 | GitHub | First Copilot app workflow | NE & West Coast devs/maintainers | CPA first verified workflow | First completed workflow after install | 530 | 260 | 3 days after verification closes |

### Dynamic retrieval checklist for the agent

Load **static** rules by `campaign_id` → brief markdown (table above). Load **per request** from SQLite/CSV:

- `marketing_requests.csv`: `as_of`, `decision_deadline`, incremental `budget_usd`, `objective`, `success_event`, `secondary_metric`, `secondary_operator`, `secondary_limit_pct`, case-specific economics (e.g. Target contribution per `ad_id`).
- `case_scopes.sqlite`: eligible markets, audiences, placements, spend caps.
- `ad_limits.sqlite`, `outcome_reports.sqlite`, `secondary_reports.sqlite`, `delivery_report.sqlite`, `ab_tests.sqlite`: evidence through `as_of`.
- `ads.sqlite`: `ad_copy`, `cta`, `media_path`, `brand`, `ad_source` (`campaign` vs `peer`).

---

## Task B — Media inventory

### Counts

| Metric | Value |
|--------|------:|
| Total files | **88** |
| `.jpg` | **60** |
| `.mp4` | **28** |
| Brand subdirectories | **39** |
| `ads` rows | **221** (`campaign` 207, `peer` 14) |
| Distinct `media_path` cells (non-empty) | **80** |
| Distinct file paths after splitting multi-path cells | **88** |

### Files per brand subdirectory

| Brand folder | Files |
|--------------|------:|
| dailyobjects | 9 |
| chagee | 6 |
| ikea, target | 4 each |
| amazon, amul, anker-soundcore, apple, att, barnes-and-noble, bose, cursor, draftkings, flipkart, ford-pro-uk, github, hersheys, jbl, linkedin, lovable, meesho, nike, nvidia, postman, puma, ramp, red-bull, renault, samsung, square, starbucks, stripe | 2 each |
| best-buy, dunkin, gong-cha-vietnam, google-pixel, lindt, new-balance | 1 each |

**Client vs peer on disk:** Folders without a campaign brief (peer/competitor creatives only): `anker-soundcore`, `best-buy`, `dunkin`, `ford-pro-uk`, `gong-cha-vietnam`, `google-pixel`, `lindt`, `meesho`, `new-balance`, `square`.

**Fanout (`campaign_13`):** Seven client ads in `ads.sqlite` with **empty `media_path`** (copy-only / no image or video asset in catalog).

### `ads.sqlite` media cross-check

- **Column:** `ads.media_path` (TEXT, NOT NULL default `''`).
- **Path format:** Usually `media/<brand>/<file>` or `<brand>/<file>`; **multi-asset carousels** use **newline-separated** paths in a single cell (notably **CHAGEE** 3-up carousels and **DailyObjects** 8-image set). Parsers must `splitlines()` and strip optional `media/` prefix.
- **Referenced vs on disk:** After normalizing and splitting, **88 referenced paths = 88 files on disk** → **0 missing**, **0 orphan**.
- **Video ads:** 92 campaign-ad rows reference `.mp4` in `media_path` (some rows are multi-image only).

### All media paths (relative to `dataset/media/`)

```
amazon/grocery-feeding-a-household-1075967455322605.mp4
amazon/grocery-fiber-staples-1651592216504856.mp4
amul/nashik-scooping-parlour-1931441694681199.jpg
amul/parbhani-parlour-1705825387657865.jpg
anker-soundcore/aeroclip-open-ear-lifestyle-preview-1018299103893792.jpg
anker-soundcore/aeroclip-reviewer-call-clarity-preview-2595000334340609.jpg
apple/android-trade-in-1059952120380116.jpg
apple/iphone-trade-in-1446205074020714.jpg
att/bring-your-phone-still-1448495016928983.jpg
att/bring-your-phone-video-1001434886017838.mp4
barnes-and-noble/calico-critters-country-home-1589523562945412.mp4
barnes-and-noble/calico-critters-cozy-cottage-1540755104503237.mp4
best-buy/garmin-holiday-smartwatch-gift-2496253980905304.jpg
bose/coastal-quietcomfort-headphones-4530401040552792.mp4
bose/coastal-sport-open-earbuds-2400310990780695.jpg
cadbury/secret-santa-jeff-15s-1869056634436699.mp4
cadbury/secret-santa-jeff-6s-1654608049659933.mp4
cadbury/secret-santa-shushing-santa-10s-4489686971290814.mp4
chagee/tiramisu-teas-1-1714832280077078-01.jpg
chagee/tiramisu-teas-1-1714832280077078-02.jpg
chagee/tiramisu-teas-1-1714832280077078-03.jpg
chagee/tiramisu-teas-2-1891550318706123-01.jpg
chagee/tiramisu-teas-2-1891550318706123-02.jpg
chagee/tiramisu-teas-2-1891550318706123-03.jpg
cursor/demo-first-review-1533986461599660.mp4
cursor/review-agent-work-faster-1594766782215046.mp4
dailyobjects/stack-leatherette-camera-control-1737526587462512.mp4
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-01.jpg
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-02.jpg
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-04.jpg
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-05.jpg
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-06.jpg
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-07.jpg
dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-08.jpg
draftkings/battle-royale-app-1697032385453118.jpg
draftkings/football-season-app-1321092556798997.jpg
dunkin/app-linked-breakfast-bundle-preview-3066598337020872.jpg
flipkart/apparel-first-order-2747340085716616.jpg
flipkart/pet-accessory-first-order-4829636330599991.jpg
ford-pro-uk/e-transit-custom-grant-1446723580690528.jpg
ford-pro-uk/ranger-72-hour-test-drive-1346224535237521.jpg
github/automate-release-notes-1123269653856922.mp4
github/one-patch-every-repo-1029248403561261.mp4
gong-cha-vietnam/mint-series-drinks-preview-1803877917548951.jpg
google-pixel/hilight-messaging-feature-preview-1961730711459941.jpg
hersheys/creme-bars-15s-1419606686685883.mp4
hersheys/creme-bars-6s-1071196952278470.mp4
ikea/free-kit-family-context-1336231831609815.jpg
ikea/wall-anchoring-dresser-1642332730796213.jpg
ikea/wall-anchoring-family-safety-1471885648118788-preview-1642332730796213.jpg
ikea/wall-anchoring-general-959169843241535-preview-1881889356124209.jpg
jbl/soundgear-sisters-getaway-1148597707925628.mp4
jbl/soundgear-sisters-training-1022795287549995.mp4
lindt/christmas-gifts-delivered-1155160400293009.jpg
linkedin/designed-to-work-1117316390974202.jpg
linkedin/views-without-conversions-1132163459198338.jpg
lovable/tools-that-fit-15s-2671352843267916.mp4
lovable/tools-that-fit-35s-1553684446562893.mp4
meesho/first-order-offer-953573607005202.jpg
meesho/returning-shopper-offer-1452758810354364.jpg
new-balance/holiday-footwear-in-store-29554070647538336.jpg
nike/air-monarch-on-and-off-field-1362780035846833.jpg
nike/air-monarch-work-3422506447952881.jpg
nvidia/ai-factory-build-1713723466935127.jpg
nvidia/ai-factory-roi-1124811817134233.jpg
postman/api-platform-finserv-guide-4126846444292440.jpg
postman/api-platform-guide-908447204974668.jpg
puma/app-early-access-1829335934289583.jpg
puma/app-exclusive-drops-1080446293931056.jpg
ramp/ai-cost-ownership-2699190287187759.jpg
ramp/ai-spend-visibility-29895819873336825.jpg
red-bull/festive-plans-1-1141689365129194.mp4
red-bull/festive-plans-2-4732549503647523.mp4
renault/discover-kangoo-28046608111677272.jpg
renault/kangoo-electric-test-drive-958576530566999.jpg
samsung/fold8-keep-group-chats-1127073049896464.mp4
samsung/fold8-quick-share-2640137879781161.mp4
square/merchant-payment-setup-1430259711995845.jpg
square/stored-card-invoice-workflow-1035355455972728.jpg
starbucks/payment-and-rewards-1154833236943632.mp4
starbucks/scheduled-pickup-1094349916323568.mp4
stripe/get-paid-without-code-956203527035969.mp4
stripe/share-a-payment-link-1683921193299585.mp4
target/airpods-max-product-still-1136690552479592.jpg
target/airpods-max-sound-waves-3648227128660176.jpg
target/apple-holiday-assortment-1332346628909092.jpg
target/apple-watch-series-12-1413050974101019.jpg
```

### `video_segment_metrics.sqlite`

**Table:** `video_segment_metrics` (594 rows)

| Column | Role |
|--------|------|
| `segment_report_id` | Primary key |
| `delivery_id` | FK-style link to `delivery_report.delivery_id` |
| `segment_start_ms`, `segment_end_ms` | Time range within the **parent video creative** for that delivery |
| `playbacks_at_start`, `playbacks_at_end` | Viewers in segment (for drop-off / retention) |
| `cta_clicks` | CTA clicks attributed to segment |
| `reported_on` | Report date |

**Linkage to ads/videos:** `video_segment_metrics.delivery_id` → `delivery_report` (`ad_id`, `scope_id`, `delivery_date`, `video_starts`, `spend_usd`, …) → `ads.ad_id` → `ads.media_path` (`.mp4`). Segments for one delivery typically tile from **0 ms** up to roughly **4–10 s** total duration (e.g. `delivery_03`: 0–10005 ms across 4 segments). Filename duration hints (e.g. Cadbury `6s`, `10s`, `15s`) align with multi-length creative variants, not with DB duration columns (duration must be inferred from segment max end or media tooling).

---

## Planned tooling (not installed in Phase 1)

| Need | Suggested approach |
|------|-------------------|
| **Image inspection** | Resolve path under `dataset/media/`; dimensions/format via Pillow or `ffprobe`; optional vision model for creative tags. OCR only if on-image text matters beyond `ad_copy`. |
| **Video frame extraction** | `ffmpeg` / `ffprobe` CLI for keyframes at `segment_start_ms`/`segment_end_ms` when correlating with `video_segment_metrics`. |
| **Audio analysis** | `ffprobe` stream metadata; optional speech-to-text if voice-over claims must match copy (most narrative is in `ad_copy` + brief). |
| **Text extraction** | Primary ad text in `ads.ad_copy` / `cta`; briefs as markdown; PDF guides referenced by Postman/NVIDIA campaigns are **not** in `media/` (downloads are exercise-log outcomes). |
| **Catalog tools** | SQLite read-only queries; `media_path` splitter for carousels; join delivery → segments → ad → file path. |

---

## Appendix — Client campaign creative mix (`ads`, `ad_source='campaign'`)

| campaign_id | # ads | Media types |
|-------------|------:|-------------|
| campaign_01 | 9 | .jpg |
| campaign_02 | 6 | .jpg |
| campaign_03 | 8 | .mp4 |
| campaign_04 | 7 | .mp4 |
| campaign_05 | 8 | .jpg |
| campaign_06 | 8 | .jpg, .mp4 |
| campaign_07 | 6 | .jpg, .mp4 (multi-image) |
| campaign_08 | 8 | .jpg |
| campaign_09 | 7 | .mp4 |
| campaign_10 | 6 | .jpg |
| campaign_11 | 5 | .mp4 |
| campaign_12 | 6 | .jpg |
| campaign_13 | 7 | **none** (empty `media_path`) |
| campaign_14 | 6 | .jpg |
| campaign_15 | 5 | .mp4 |
| campaign_16 | 6 | .jpg |
| campaign_17 | 6 | .jpg |
| campaign_18 | 7 | .mp4 |
| campaign_19 | 11 | .jpg |
| campaign_20 | 7 | .jpg |
| campaign_21 | 5 | .jpg |
| campaign_22 | 7 | .jpg (carousel) |
| campaign_23 | 9 | .mp4 |
| campaign_24 | 8 | .mp4 |
| campaign_25 | 7 | .mp4 |
| campaign_26 | 5 | .jpg, .mp4 |
| campaign_27 | 7 | .mp4 |
| campaign_28 | 5 | .jpg |
| campaign_29 | 8 | .mp4 |
| campaign_30 | 7 | .mp4 |