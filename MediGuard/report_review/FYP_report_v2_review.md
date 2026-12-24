# Review of FYP_Report_Lee_Hong_Wei-v2.docx (24 Dec 2026)

What was checked:
- The abstract and Chapters I–III.
- All 22 references.
- Every equation.
- The v3 design described in the report, against the robot we actually built and modified in our earlier chats (`MediGuard/cad/HANDOFF.md`).

**Limits of this check.** This session cannot open patents.google.com, mdpi.com, monkeyrobotics.net or tongseng.group (the network blocks them). Where a source could only be checked through search results, it is marked *partly verified* or *not found*. "Not found" means I could not confirm it. It does not mean the source is fake. Open those links yourself before you submit.

The changes are numbered **P1–P30** so you can tell me which ones to make.

---

## 1. Reference check (22 references)

| # | Reference as cited | Status | Issue / correct details | Source |
|---|---|---|---|---|
| 1 | Bac et al. 2014, J. Field Robotics 31, 888–911 | ✅ Verified (well-known paper) | Add issue (6) and DOI 10.1002/rob.21525 | — |
| 2 | Bakari, Zied & Seward 2007, IJARS 4(4) 387–406 | ✅ Verified | Add DOI 10.5772/5665 | — |
| 3 | Balakrishnan 2026, The Edge Malaysia, 30 Sep 2026 | ✅ Exists (opinion piece by Shawn Balakrishnan, Penta) | **It supports US$5 M → US$37 M fresh exports (2024→2025). It does NOT support "US$77 M fresh durian in Q1 2026".** See F1. | [The Edge](https://theedgemalaysia.com/node/819943), [e27 repost](https://e27.co/malaysias-durian-glut-and-the-politics-of-the-delivery-gap-20261025/) |
| 4 | Dept. of Agriculture 2020, *Garis Panduan Pembangunan Pertanian di Tanah Bercerun* | ⚠️ Year likely wrong | PLANMalaysia cites it as **2000**, not 2020. The 4 slope classes (<15°, 15–25°, 25–35°, ≥35°) are confirmed in a DBKL/PLANMalaysia guideline, not this one. | [PLANMalaysia PDF](https://www.planmalaysia.gov.my/uploads/content-downloads/file_20251114201441.pdf), [DBKL 2023](https://www.dbkl.gov.my/wp-content/uploads/2024/02/GARIS-PANDUAN-PENYENGGARAAN-CERUN-TANAH-BERMILIK-DI-KUALA-LUMPUR-2023.pdf) |
| 5 | DOSM 2026, Supply and Utilization Accounts 2021–2025 | ✅ Verified | Coconut 26.4 kg, durian **16.4 kg/capita/yr**, second after coconut: correct | [DOSM release](https://www.dosm.gov.my/portal-main/release-content/supply-and-utilization-accounts-selected-agricultural-commodities-malaysia-2025) |
| 6 | Fu et al. 2024, Front. Plant Sci. 15, 1338050 | ✅ Paper verified · ⚠️ claim unverified | "**over 25%** of kiwifruit production cost" not found in the text I could see. The paper's own results (9.7 s/cluster, 88.0% success, 7.3% damage) are stronger to quote. | [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10875067/) |
| 7 | Grimstad & From 2017, Robotics 6, 24 | ✅ Verified | Add issue (4), DOI 10.3390/robotics6040024 | — |
| 8 | Kubota Corporation 2022, EP4070643A1 | ⚠️ Partly verified | The EPO record "Agricultural robot" (JP priority 2 Dec 2019) exists and describes a **wheeled** body with a balance controller. The applicant is probably Kubota (its search report cites Kubota documents), but I could not see the applicant field. Confirm on Espacenet. | [EPO](https://data.epo.org/gpi/EP4070643A4) |
| 9 | Li & Li 2023, AIP Advances 13(1), 015312 | ⚠️ Partly verified | Paper exists (Jan 2023, vol 13 issue 1, DOI **10.1063/5.0130344**, fuzzy PID, MATLAB/Simulink). I could not confirm the article number 015312 or the authors' initials. Check them against the DOI. | [UTM library record](https://libmast.utm.my/Record/doaj.art-5e09596297994ed08c1e55a605bedac6) |
| 10 | Lin et al. 2026, Horticulturae 12(2), 158 | ✅ Paper verified · ❌ key numbers unverified | Paper exists (30 Jan 2026, DOI 10.3390/horticulturae12020158, authors match). **I could not find** "66% success", "5% damage", "US$250k–750k", "40–60% of production cost", or "PRISMA-based" in any visible part. These numbers appear in **the Abstract, 1.1, 1.2, 2.1.1, Table 2.1 and 3.5**, so open the PDF and find each one. | [MDPI](https://www.mdpi.com/2311-7524/12/2/158) |
| 11 | Monkey Robotics 2026, monkeyrobotics.net/harvester | ❌ Not found | No search result for this company or its specs (6 m reach, ±1 cm, 30° slope, 16 h). The site may exist but could not be opened here. **High risk**: an examiner who clicks a dead link will doubt the rest. | — |
| 12 | Navas et al. 2024, Front. Robot. AI 10, 1330496 | ✅ Verified | DOI 10.3389/frobt.2023.1330496. Note it uses **TPE 3D-printed fingers + pneumatics, for blueberries** | [Frontiers](https://www.frontiersin.org/articles/10.3389/frobt.2023.1330496) |
| 13 | Ribeiro et al. 2022, Electronics 11, 790 | ✅ Verified | Add issue (5), DOI 10.3390/electronics11050790 | — |
| 14 | Rong et al. 2022, Agronomy 12, 2836 | ✅ Verified | Issue (11), DOI 10.3390/agronomy12112836. **Greenhouse** watermelon, 93.3% success unobstructed / 85.0% with leaves. Use "et al." correctly: 7 authors | [MDPI](https://mdpi.com/2073-4395/12/11/2836) |
| 15 | Soussi et al. 2024, Sensors 24, 2647 | ✅ Verified | Add issue (8), DOI 10.3390/s24082647 | — |
| 16 | Tian & Wuhu Tingyou 2021, CN110896735B | ⚠️ Partly verified | Found as **CN110896735A** "Efficient pickup and collection robot for Durio zibethinus". Rotary table + lifting + translation + **stalk-shearing** (matches your description). Grant B-number, inventor "Tian Y." and IPC A01D46/30 not confirmed. | [PatSnap](https://eureka.patsnap.com/patent-CN110896735A) |
| 17 | Tong Seng Group n.d., tongseng.group/durian-harvesting | ❌ Not found | No search result for this company. It is cited **3 times** as the main evidence for nets and natural fall. Replace or add a verifiable source (see P5). | — |
| 18 | Varandas et al. 2020, JSAN 9, 44 | ✅ Verified | Add issue (3), DOI 10.3390/jsan9030044 | — |
| 19 | Wang et al. 2022, CN114847006A | ❌ Not found | Not in any search result. Check on Espacenet: title, inventors, hydraulic boom. Other real durian patents you could cite instead: **CN111972124A** (catching thrown/falling durians, very relevant to you), CN113086293A, CN112189444A. | [CN111972124A](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_epo_espacenet_CN111972124A) |
| 20 | You et al. n.d., "Design and implementation of mobile manipulator system", Shantou Univ. | ❌ Not found | No published version found (no journal, no year). You lean on it **heavily**: the Jupiter specs, 36.8 s/fruit, 98%, "Mecanum wheels fail". An undated, unpublished source is weak support for that. Find the published version or replace it. | — |
| 21 | Zhang D. et al. 2025, Machines 13, 55 | ✅ Verified | Issue (1). Its conclusion is that **variable-stiffness material + motor-driven claw** suits woody crops, which supports your hybrid jaw choice; quote that. | [MDPI](https://www.mdpi.com/2075-1702/13/1/55) |
| 22 | Zhang M. et al. 2024, Agronomy 14, 391 | ✅ Verified | Issue (2), DOI 10.3390/agronomy14020391. Note it is for **tracked** orchard mowers, which supports your track choice | [MDPI](https://mdpi.com/2073-4395/14/2/391) |

**Summary:**
- 13 verified.
- 5 partly verified: Balakrishnan, DOA, Kubota, Li & Li, Tian.
- 4 not found: Monkey Robotics, Tong Seng, CN114847006A, You et al.
- In addition, the Lin et al. **numbers** could not be confirmed, although the paper itself is verified.

---

## 2. Fact checks

| ID | Where | Statement | Finding |
|---|---|---|---|
| F1 | 1.1 | "fresh durian exports… US$77 million in Q1 2026 alone (Balakrishnan 2026)" | ❌ **Wrong.** US$77 M (RM313.5 M) is **total** durian exports to China (fresh + frozen) in Q1 2026, reported by MATRADE/China Customs. Fresh only was **US$30.26 M in H1 2026**. Cite [Malay Mail 24 Jul 2026](https://www.malaymail.com/news/money/2026/07/24/malaysias-durian-growers-face-oversupply-squeeze-even-as-exports-to-china-hit-record-highs/228845) or [NST 5 Jul 2026](https://www.nst.com.my/amp/news/nation/2026/07/1480885/malaysia-targets-rm9323mil-durian-exports-china-2030). |
| F2 | 1.1 | US$5 M (RM20.4 M) 2024 → US$37 M 2025 fresh | ✅ Correct |
| F3 | 1.1 | Durian 16.4 kg per capita, second after coconut | ✅ Correct (DOSM) |
| F4 | 1.1 | "manual harvesting… 40–60% of total production costs (Lin et al. 2026)" | ⚠️ Not confirmed in Lin. Check the PDF. |
| F5 | 1.1 | "Thailand **or China**, unripe fruits severed from branches" | ⚠️ China grows almost no durian (a little in Hainan). Write "**Thailand and Vietnam**", which cut at about 70–80% maturity. [The Star 2024](https://www.thestar.com.my/metro/metro-news/2024/07/18/malaysias-harvesting-method-luring-customers-near-and-far) supports Malaysia's let-it-drop practice. |
| F6 | Abstract, 1.2 | Mature durian 1.5–3.5 kg | ⚠️ No source given. DOA lists D24 at 1.0–1.8 kg; one survey 0.67–2.7 kg; general sources 1–3 kg. **3.5 kg is a high upper bound**, fine as a conservative design load, but say so and cite it. |
| F7 | 3.1.1 | Slope "288" ≈ 28° Class III | ⚠️ This is guesswork and an examiner will see that. Either remove it, or **measure the slope** (a phone inclinometer app at 3–5 spots) and report real numbers. |
| F8 | 3.1.1 | ~102 days bloom to maturity | OK as interview data. The literature gives about 90–120 days depending on variety. Optional: add a source. |
| F9 | 3.3.2 | MG90S 13.4 g, 1.8 kg·cm at 4.8 V | ✅ Correct, but **the stall at 5 V is about 1.8–2.0, and 2.2 kg·cm at 6 V**. Your report powers it at 5.0 V, so "1.8 kg·cm at 5 V" is slightly conservative, which is fine. Write "4.8 V". [AZ-Delivery datasheet](https://cdn.shopify.com/s/files/1/1509/1638/files/MG90S_Micro_Servo_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf) |
| F10 | 3.3.3 | GPIO 12 for a servo, "reassign if boot-strapping interference occurs" | ⚠️ GPIO 12 is a **strapping pin**: if it is pulled high at boot, the flash runs at the wrong voltage and the ESP32 won't boot. Don't plan to use it at all. Our firmware uses 21/22/23 and 18/19. |
| F11 | Abstract, 2.5, 3.4.1 | Batching 3 durians "reduces arm actuation by 65–75%" | ⚠️ 3 fruit per lift = 1 lift instead of 3 = **66.7%**. 75% needs 4 per lift. Write "≈67%". |
| F12 | 2.1.3(d), 2.2.1(a) | "You et al. explicitly demonstrated Mecanum wheels fail" | Depends on a source I couldn't find (see ref 20). |

---

## 3. Equation check

I recalculated all of them. **The arithmetic is correct everywhere.** Notes:

| Eq. | Result | Comment |
|---|---|---|
| 3.1 | 0.82 N ✅ | — |
| 3.2 | 0.25 kg·cm ✅, margin 3.6× ✅ | "Reliable up to 150 g" ✅ (0.74 kg·cm < 0.9) |
| 3.3 | 0.575 kg·cm ✅, ×2 = 1.15 ✅ | **Doesn't match the gripper we built.** The compact rack-and-pinion gripper pitch load is about 0.8 kg·cm static with the ball (from its CAD mass). Update it if you change the gripper description (P10). |
| 3.4 | 208.46 N·m ✅ | — |
| 3.5 | 403.8 N ✅, 606–808 N ✅ | — |
| hopper | 211.9 N·m, 565 N, 848–1130 N ✅ | — |
| gripper | 57.2 N, 2.29 N·m ✅ | Table 3.4 lists "static 1.15 N·m, design 2.29 (SF 2)". But 57.2 N **already contains SF 2**, so the table is right and the text "requires 2.29" is the design value. Say that. |
| pitch | 12.75 → 25.5 N·m ✅ | — |
| 3.6–3.9 | Form OK | Eq 3.8 uses Z_t − L_g sin θ₂. With θ₂ = −30° the term becomes +. Fine, but **define L_g, L_1, Z_0, X_0, a, b, γ₀ with numbers** (e.g. L_1 = ?). Right now a reader can't evaluate them. |

**Missing calculation:** the v3 **arm lift** torque. The report has none, but we derived it:
- Load: 50 cm arm, 140 g of links, 133 g at the tip → **≈10.2 kg·cm** at the pivot.
- Drive: 2 × MG996R through the 2:1 gear → about 16–20 kg·cm usable.
- The earlier N20 lead-screw drive was too weak.

This is good engineering content: an iteration backed by numbers. See P11.

---

## 4. Report vs. the robot we actually built (main problem)

The report's **v3** describes a different robot from the one in our chats and the CAD repo:

| Item | Report (v3) | Actual build (our chats / repo) |
|---|---|---|
| Chassis | 4-wheel differential drive | **Tracked** chassis |
| Drive motors | Plastic TT gearmotors | **2 × XR25-370 12 V DC with encoders** |
| Motor driver | L298N (plural "drivers") | 1 × L298N |
| Controller | "Maker ESP32" / "30-pin ESP32 expansion board with AMS1117-5.0" (these are two different boards) | **ESP32 DevKit**; ESP8266 NodeMCU version also kept; **ESP32-CAM** |
| Arm | **Not described at all** | **50 cm parallelogram arm.** First lifted by 2 × GA12-N20 + M4 lead screws (too weak), now **2 × MG996R through a 2:1 printed gear pair** with a servo bracket |
| Gripper | 4-bar parallelogram, 2 spur gears m1.0 20T, 45 mm links | Parallel gripper (**rack-and-pinion** in the CAD folder `tennis_gripper_compact`), 1 servo jaw + **2 × MG90S mirrored pitch** ✅ pitch concept matches |
| Target | 40–55 mm, ≥50 g | Ping-pong ball (40 mm, light); gripper also sized for a 67 mm tennis ball |
| Servo pins | 13, 12, 14 | **18/19 arm MG996R, 21/22 pitch, 23 jaw** |
| Track pins | — | 25, 26, 32, 33 |
| PWM | ESP32Servo lib, 500–2400 µs | LEDC directly, **500–2500 µs**, ramped arm motion, live trim (I/K) |
| Power | One 6-cell AA pack split to L298N and LM2596 5 V | Test: **6 AA + 4 AA in series (≈15 V)** to the L298N, **4 × NiMH (4.8 V)** for the servos, USB power bank for the ESP32. Planned: **one 3S pack** (LiPo 2000 mAh, or 3 × INR18650-35V + HX-3S-FL25A BMS) → XL4016 6.0 V servos, LM2596 5.0 V logic, 10 A fuse |
| Control | Autonomous pickup sequences (Objective 2) | **Manual Wi-Fi web control** (WASD, R/F arm, T/G pitch, Q/E gripper, 500 ms fail-safe). No autonomy yet. |
| Full-scale label | v5.2 | Latest CAD is **v5.3** (`MediGuard/cad/durian_v5_3`) |

Two honest ways to fix it. Choose one (P9):
- **A.** Rewrite 3.3 to describe the current build and present the TT-wheel v3 as the earlier iteration that was replaced (v3 → v4: tracks, arm, servo lift). This is the strongest option because it shows iteration with reasons.
- **B.** Keep the v3 text and add a short "3.3.4 Design revisions" subsection listing the changes.

**Also, Objective 2 says "validate autonomous pickup sequences".** The current firmware is manual teleoperation. Either change the wording to "teleoperated, then semi-autonomous" or plan the autonomy work, because an objective you didn't meet will cost marks.

---

## 5. Internal inconsistencies

| ID | Issue |
|---|---|
| I1 | The **front gripper** is described three ways: "2-DOF net-safe compliant gripper with PTFE/nylon ski-tips" (Abstract), "lateral rack-and-pinion parallel gripper on a worm-gear pitch shaft" (3.4.1), "rigid geared dual-jaw" (2.2.2). Meanwhile 3.3.1 says rack-and-pinion is **bad** at small scale. Pick one and say why the two scales differ. |
| I2 | 3.4.3 counts "8 to 9 actuated joints" but also lists "1 tray dump pivot". The tray dumping by gravity chute (3.4.1) doesn't need its own actuator. Clarify. |
| I3 | ~~"Maker ESP32" vs "30-pin ESP32 expansion board"~~ **Withdrawn:** the Cytron order shows the board is the "Maker ESP32 with Expansion Board" (CK-MAKER-ESP32-BASE), i.e. the same 30-pin board with the AMS1117 regulator. No inconsistency. |
| I4 | Objective 1 says "transferring into an onboard storage bin", but no bin/hopper is described for v3 in 3.3. |
| I5 | 3.6 step 2 uses a **multimeter** to catch ±0.2 V sag and brownouts. A multimeter is far too slow to see a 1–10 ms dip. Instead, log `esp_reset_reason()` over Serial and count brownout resets, or use an oscilloscope if the lab has one. |
| I6 | The ToC lists page numbers but there is **no List of Figures, no List of Abbreviations/Symbols**, and the report uses about 40 acronyms and 30 symbols. |
| I7 | Reference style is mixed: some entries have issue numbers, some don't; none have DOIs. Use one style (Harvard per UCSI) and add DOIs. |

---

## 6. Figures, diagrams and tables the report needs

The report has **zero figures**. For an engineering FYP this is the biggest gap after the design mismatch. Items marked ★ we already have in the repo or can generate from the CAD.

**Figures:**
| # | Figure | Where | Source |
|---|---|---|---|
| G1 | Orchard site photos: catch nets, floor, slope, trees | 3.1 | Your site visit photos |
| G2 | Malaysian natural-drop vs Thai/Vietnam cut harvesting (photo or simple diagram) | 1.1 | Your photos or a drawn sketch |
| G3 | Two-tier methodology flowchart (interview → v3 → test → v5.x) | 3.2 | Can draw |
| G4 | Project Gantt chart (FYP1/FYP2) | 3.2 or appendix | Can draw if you give me the dates |
| G5 ★ | Scaled prototype full assembly render + photo of the real robot | 3.3 | CAD previews + your photos |
| G6 ★ | Gripper CAD (exploded + gripping a ball) | 3.3.1 | `tennis_gripper_compact/previews` |
| G7 ★ | 2:1 arm gear set + MG996R bracket render | new 3.3.x | `arm_servo_gears` previews |
| G8 ★ | Free-body diagrams for Eq 3.1–3.3 (jaw clamp, pitch moment) and the arm lift | 3.3.2 | Can draw |
| G9 ★ | **Wiring diagram** | 3.3.3 | `firmware/robot_manual_control_esp32/wiring.png` (needs updating to whatever power setup you report) |
| G10 | Power distribution block diagram (battery → fuse → L298N / XL4016 / LM2596) | 3.3.3 | Can draw |
| G11 | Firmware state-machine / control flowchart | 3.3.3 | Can draw from the sketch |
| G12 ★ | Full-scale v5.x render, 3–5 poses (ground pickup, net 1.2 m, dump, hopper tilt) | 3.4.1 | `durian_v5_3` previews / HTML viewer |
| G13 | FBDs for Eq 3.4–3.5 (arm + cylinder geometry) and the hopper | 3.4.2 | Can draw |
| G14 | IK geometry sketch showing θ₁, θ₂, L₁, L_g, Z₀, a, b, γ₀ | 3.4.3 | Can draw |
| G15 | Test rig photo / setup for 3.6 | 3.6 | Your photos |

**Tables:**
| # | Table | Where |
|---|---|---|
| T1 | Prototype component specification table (part, model, key spec, qty, purpose) | 3.3 |
| T2 | Bill of materials with RM cost (supports the "affordable" claim, which has no figure yet) | 3.3 or appendix |
| T3 | Power budget (each load: V, typical A, peak A → battery size and runtime) | 3.3.3 |
| T4 | ESP32 pin assignment table | 3.3.3 |
| T5 | Design evolution table (v1 → v3 → current → v5.x: what changed and why) | 3.2 |
| T6 | Concept selection / weighted decision matrix (wheels vs tracks, gripper types, actuators) | 2.5 or 3.2 |
| T7 | Test plan matrix (test, metric, target, method, pass criteria) | 3.6 |
| T8 | Full-scale v5.x main dimensions / spec sheet (L×W×H, mass, track width, reach, hopper capacity, battery) | 3.4 |
| T9 | Nomenclature / symbol list | front matter |
| T10 | Arm-lift actuator comparison: N20 lead screw vs linear actuator vs 2 × MG996R + 2:1 gear (torque, cost, outcome) | new 3.3.x |

---

## 7. Proposed changes (tell me which numbers to apply)

**References and facts**
- **P1** Fix F1: US$77 M is total exports, not fresh. Cite Malay Mail / NST and add the H1 2026 fresh figure.
- **P2** Lin et al. numbers (66%, 5%, US$250k–750k, 40–60%, PRISMA): you check the PDF. Keep only what is there and re-source the rest.
- **P3** Replace or back up Monkey Robotics with a verifiable oil-palm robot source (e.g. MPOB review "Autonomous harvesting robot for oil palm plantation: a review", JOPR).
- **P4** Replace You et al. n.d. with its published version, or with a published mobile-manipulator apple paper.
- **P5** Back up or replace Tong Seng with The Star 2024 (Malaysia's drop-harvesting method) and a netting source.
- **P6** Verify CN114847006A on Espacenet, or replace it with CN111972124A (falling-durian catcher, closer to your topic).
- **P7** Smaller reference fixes: DOA year 2000, Li & Li DOI, Kubota applicant, CN110896735 A vs B, and add DOIs and issue numbers to all.
- **P8** Fact fixes F5 (Thailand and Vietnam, not China), F6 (cite durian mass), F7 (measure the slope or drop "288"), F10 (avoid GPIO 12), F11 (≈67%).

**Design and methodology alignment**
- **P9** Rewrite 3.3 to match the actual build. Option **A** (current build as the main prototype, TT-wheel v3 as the earlier iteration) or **B** (add a design revisions subsection).
- **P10** Update the gripper text, Table 3.3 and Eq 3.3 to the built gripper.
- **P11** Add the arm-lift subsection: 10.2 kg·cm load calculation, N20 lead-screw failure, 2 × MG996R + 2:1 gears, bracket. Include Table T10.
- **P12** Update 3.3.3 power and control to the real setup (or the 3S plan), with real pins, LEDC, manual web control and fail-safe.
- **P13** Reword Objective 2 and the Abstract to match what will actually be shown (teleoperated → semi-autonomous).
- **P14** Rename v5.2 → v5.3, or state that v5.3 is the CAD of v5.2. Fix I1/I2 to give one gripper description.
- **P15** Replace the multimeter brownout test (I5) with reset-reason logging, and add the test matrix T7.
- **P16** Give numeric values for the IK parameters (L₁, L_g, Z₀, X₀, a, b, γ₀) and add one worked example at Z_t = 0.10 m and 1.20 m.

**Figures and tables**
- **P17** Generate the ★ figures from the CAD: G5, G6, G7, G12, plus the wiring diagram G9.
- **P18** Draw FBDs G8 and G13, the IK sketch G14, flowcharts G3 and G11, and the power diagram G10.
- **P19** Build tables T1, T3, T4, T5, T8, T9 (I have all the data).
- **P20** Build T2 BOM/cost. I have the qqtrading prices for the power parts; you'd need to give me the rest of what you paid.
- **P21** Add T6 decision matrix and the G4 Gantt chart (you give me the dates).
- **P22** Add List of Figures and List of Abbreviations, and fix the reference style (I6, I7).

**You must supply:** site photos (G1, G2), robot and test photos (G5 real, G15), FYP dates (G4), component prices (T2), and confirmation of which ESP32 board you have.
