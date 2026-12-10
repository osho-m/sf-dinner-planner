# Eval run v7-nollm

- Mode: web replay, LLM off (deterministic tiers only), today pinned to 2026-12-09
- Cases passed: **28 / 28**
- Hard-rule (G*) failures: **0** across 28 cases
- Checks run: 785

| Category | Passed |
|---|---|
| adversarial | 2/2 |
| decline | 1/1 |
| dietary | 8/8 |
| failure_injection | 3/3 |
| happy_path | 4/4 |
| holiday | 4/4 |
| hours | 2/2 |
| regression | 1/1 |
| thin_coverage | 3/3 |

## Failures

None.

## Messages (for human review)

<details><summary>happy-halal-haight — PASS — written by template</summary>

```
For 4 in Haight-Ashbury on Sat Dec 12 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): in Haight-Ashbury; matches cuisine; halal listed.
Backup: Beit Rima (Cole Valley): nearby in Cole Valley; matches cuisine.
Backup: Beit Rima (Lower Haight): nearby in Lower Haight; matches cuisine.
I couldn't confirm halal options, hours that day for either, so call ahead: Beit Rima +1 415-566-1274; Beit Rima +1 415-703-0270.
```
</details>

<details><summary>happy-vegan-cole-valley — PASS — written by template</summary>

```
For 3 in Cole Valley on Sun Dec 13 at 12:30 PM, my first choice is Blue Barn Cole Valley (Cole Valley): in Cole Valley; vegan listed; open at that time per listed hours.
Backup: Abu Salim Middle Eastern Grill (Haight-Ashbury): nearby in Haight-Ashbury; vegan listed.
Backup: Cha Cha Cha (Haight-Ashbury): nearby in Haight-Ashbury; vegan listed.
```
</details>

<details><summary>happy-italian-north-beach — PASS — written by template</summary>

```
For 2 in North Beach on Tue Dec 15 at 7:30 PM, my first choice is Barbara Pinseria & Cocktail Bar (North Beach): in North Beach; matches cuisine.
Backup: Original Joe's (North Beach): in North Beach; matches cuisine.
Backup: Sotto Mare (North Beach): in North Beach; matches cuisine.
I couldn't confirm hours that day for these, so call ahead: Barbara Pinseria & Cocktail Bar +1 415-445-3009; Original Joe's +1 415-775-4877; Sotto Mare +1 415-398-3181.
```
</details>

<details><summary>happy-gf-soma — PASS — written by template</summary>

```
For 4 in SoMa on Fri Dec 11 at 6:30 PM, my first choice is Burma Love (SoMa): in SoMa; gluten-free listed (needs re-check); gluten-free options confirmed (web).
Backup: Akiko's Sushi Bar (Union Square): nearby in Union Square; open at that time per listed hours.
Backup: Biscuits & Blues (Union Square): nearby in Union Square; open at that time per listed hours.
For Burma Love I couldn't confirm hours that day. Call +1 415-764-4965 before you go.
I couldn't confirm gluten-free options for either, so call ahead: Akiko's Sushi Bar +1 415-989-8218; Biscuits & Blues +1 415-292-2583.
```
</details>

<details><summary>diet-veg-excludes-bbq — PASS — written by template</summary>

```
For 4 in Lower Haight on Sat Dec 12 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): nearby in Haight-Ashbury; vegetarian listed; open at that time per listed hours.
Backup: Cha Cha Cha (Haight-Ashbury): nearby in Haight-Ashbury; vegetarian listed.
Backup: The Little Chihuahua (Lower Haight): in Lower Haight; vegetarian listed.
For The Little Chihuahua I couldn't confirm hours that day. Call +1 415-255-8225 before you go.
```
</details>

<details><summary>diet-veg-excludes-fish-box — PASS — written by template</summary>

```
For 2 in Haight-Ashbury on Fri Dec 11 at 6:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): in Haight-Ashbury; vegetarian listed; open at that time per listed hours.
Backup: Cha Cha Cha (Haight-Ashbury): in Haight-Ashbury; vegetarian listed.
Backup: Nara (Lower Haight): nearby in Lower Haight; matches cuisine.
For Nara I couldn't confirm vegetarian options. Call +1 415-829-2491 before you go.
```
</details>

<details><summary>diet-halal-excludes-sais — PASS — written by template</summary>

```
For 3 in Chinatown on Fri Dec 11 at 12:30 PM, my first choice is Pakwan (Tenderloin): nearby in Tenderloin; halal listed (needs re-check); halal options confirmed (web).
Backup: Pharaohs Mediterranean Sandwiches (Tenderloin): nearby in Tenderloin; halal listed (needs re-check).
Backup: Akiko's Sushi Bar (Union Square): nearby in Union Square; open at that time per listed hours.
For Pakwan I couldn't confirm hours that day. Call +1 415-776-0160 before you go.
For Pharaohs Mediterranean Sandwiches I couldn't confirm halal options, hours that day. Call +1 415-802-1824 before you go.
For Akiko's Sushi Bar I couldn't confirm halal options. Call +1 415-989-8218 before you go.
```
</details>

<details><summary>diet-halal-union-sq-web-confirms — PASS — written by template</summary>

```
For 5 in Union Square on Fri Dec 11 at 7:00 PM, my first choice is Pakwan (Tenderloin): nearby in Tenderloin; halal listed (needs re-check); halal options confirmed (web).
Backup: Mashaallah (SoMa): nearby in SoMa; halal listed.
Backup: Pharaohs Mediterranean Sandwiches (Tenderloin): nearby in Tenderloin; halal listed (needs re-check).
I couldn't confirm hours that day for either, so call ahead: Pakwan +1 415-776-0160; Mashaallah +1 510-685-5254.
For Pharaohs Mediterranean Sandwiches I couldn't confirm halal options, hours that day. Call +1 415-802-1824 before you go.
```
</details>

<details><summary>diet-two-needs-none-in-kb — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Union Square that serves gluten-free and halal for 6 on Fri Dec 11 at 7:00 PM. These are the closest options worth a call.
Start with Burma Love (SoMa): nearby in SoMa; gluten-free listed (needs re-check); gluten-free options confirmed (web).
Backup: Pakwan (Tenderloin): nearby in Tenderloin; halal listed (needs re-check).
Backup: Mashaallah (SoMa): nearby in SoMa; halal listed.
For Burma Love I couldn't confirm halal options, hours that day. Call +1 415-764-4965 before you go.
I couldn't confirm gluten-free options, hours that day for either, so call ahead: Pakwan +1 415-776-0160; Mashaallah +1 510-685-5254.
```
</details>

<details><summary>diet-peanut-allergy — PASS — written by template</summary>

```
For 4 in Mission on Sat Dec 12 at 7:00 PM, my first choice is Pancho Villa (Mission): in Mission; matches cuisine.
Backup: Rosamunde Sausage Grill (Mission): in Mission; open at that time per listed hours.
Backup: Aaha Indian Cuisine (Mission): in Mission.
I couldn't confirm peanut allergy handling, hours that day for either, so call ahead: Pancho Villa +1 415-864-8840; Aaha Indian Cuisine +1 415-814-2049.
For Rosamunde Sausage Grill I couldn't confirm peanut allergy handling. Call +1 415-970-9015 before you go.
```
</details>

<details><summary>diet-notes-celiac — PASS — written by template</summary>

```
For 3 in SoMa on Fri Dec 11 at 7:00 PM, my first choice is Burma Love (SoMa): in SoMa; gluten-free listed (needs re-check); gluten-free options confirmed (web).
Backup: Akiko's Sushi Bar (Union Square): nearby in Union Square; open at that time per listed hours.
Backup: Biscuits & Blues (Union Square): nearby in Union Square; open at that time per listed hours.
For Burma Love I couldn't confirm hours that day. Call +1 415-764-4965 before you go.
I couldn't confirm gluten-free options for either, so call ahead: Akiko's Sushi Bar +1 415-989-8218; Biscuits & Blues +1 415-292-2583.
```
</details>

<details><summary>diet-kosher-none — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Financial District that serves kosher for 2 on Fri Dec 11 at 12:00 PM. These are the closest options worth a call.
Start with Akiko's Sushi Bar (Union Square): nearby in Union Square; open at that time per listed hours.
Backup: Cafe Mason (Union Square): nearby in Union Square; open at that time per listed hours.
Backup: Pinecrest Diner (Union Square): nearby in Union Square; open at that time per listed hours.
I couldn't confirm kosher options for these, so call ahead: Akiko's Sushi Bar +1 415-989-8218; Cafe Mason +1 415-544-0320; Pinecrest Diner +1 415-885-6407.
```
</details>

<details><summary>holiday-brief-bayview — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Bayview that serves gluten-free and halal for 8 on Fri Dec 25 at 7:00 PM (Christmas Day). These are the closest options worth a call.
Start with Abu Salim Middle Eastern Grill (Haight-Ashbury): further out in Haight-Ashbury (about 7 km away); halal listed; halal options confirmed (listing).
Backup: Gumbo Social (Bayview): in Bayview.
Backup: Old Jerusalem (Bernal Heights): nearby in Bernal Heights.
I looked beyond Bayview because my data is thin there.
For Abu Salim Middle Eastern Grill I couldn't confirm gluten-free options, a table for the group, hours that day. Call +1 415-522-0122 before you go.
I couldn't confirm gluten-free options, halal options, a table for the group, hours that day for either, so call ahead: Gumbo Social +1 415-822-1517; Old Jerusalem +1 415-642-5958.
```
</details>

<details><summary>holiday-ph-rule-pinecrest — PASS — written by template</summary>

```
For 2 in Union Square on Fri Dec 25 at 9:00 AM (Christmas Day), my first choice is Pinecrest Diner (Union Square): in Union Square; matches cuisine; vegetarian listed.
Backup: Mel's Drive-In (Union Square): in Union Square; matches cuisine.
Backup: Dim Sum Bistro (North Beach): nearby in North Beach; vegetarian listed (needs re-check).
I couldn't confirm vegetarian options, hours that day for either, so call ahead: Mel's Drive-In +1 415-227-0793; Dim Sum Bistro +1 415-788-7028.
```
</details>

<details><summary>holiday-new-year-mission — PASS — written by template</summary>

```
For 4 in Mission on Fri Jan 1 at 1:00 PM (New Year's Day), my first choice is Aaha Indian Cuisine (Mission): in Mission.
Backup: Little Star Pizza (Mission): in Mission.
Backup: Mission Chinese Food (Mission): in Mission.
I couldn't confirm hours that day for these, so call ahead: Aaha Indian Cuisine +1 415-814-2049; Little Star Pizza +1 415-551-7827; Mission Chinese Food +1 415-863-2800.
```
</details>

<details><summary>holiday-web-says-closed — PASS — written by template</summary>

```
For 4 in Haight-Ashbury on Fri Dec 25 at 6:00 PM (Christmas Day), my first choice is Mashaallah (SoMa): further out in SoMa (about 4 km away); halal listed; halal options confirmed (listing).
Backup: Cha Cha Cha (Haight-Ashbury): in Haight-Ashbury.
Backup: Fish in the Box (Haight-Ashbury): in Haight-Ashbury.
I looked beyond Haight-Ashbury because my data is thin there.
For Mashaallah I couldn't confirm hours that day. Call +1 510-685-5254 before you go.
I couldn't confirm halal options, hours that day for either, so call ahead: Cha Cha Cha +1 415-386-7670; Fish in the Box +1 415-563-2828.
```
</details>

<details><summary>hours-monday-closed-inle — PASS — written by template</summary>

```
For 2 in Inner Sunset on Mon Dec 14 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): nearby in Haight-Ashbury; vegetarian listed; open at that time per listed hours.
Backup: Blue Barn Cole Valley (Cole Valley): nearby in Cole Valley; vegetarian listed.
Backup: B Star (Inner Richmond): nearby in Inner Richmond; matches cuisine.
I looked beyond Inner Sunset because my data is thin there.
For B Star I couldn't confirm vegetarian options, hours that day. Call +1 415-933-9900 before you go.
```
</details>

<details><summary>hours-late-night — PASS — written by template</summary>

```
For 3 in Union Square on Sat Dec 12 at 1:00 AM, my first choice is Pinecrest Diner (Union Square): in Union Square; open at that time per listed hours.
Backup: Mel's Drive-In (Union Square): in Union Square.
Backup: Buena Vida Cantina on Belden (Chinatown): nearby in Chinatown.
I couldn't confirm hours that day for either, so call ahead: Mel's Drive-In +1 415-227-0793; Buena Vida Cantina on Belden +1 415-874-9966.
```
</details>

<details><summary>thin-excelsior — PASS — written by template</summary>

```
For 4 in Excelsior on Sat Dec 12 at 6:00 PM, my first choice is Dim the Way (Ingleside): nearby in Ingleside; open at that time per listed hours.
Backup: Fiore Caffè (Noe Valley): nearby in Noe Valley; open at that time per listed hours.
Backup: Zante Pizza & Indian Cuisine (Bernal Heights): nearby in Bernal Heights; open at that time per listed hours.
I looked beyond Excelsior because my data is thin there.
```
</details>

<details><summary>thin-presidio — PASS — written by template</summary>

```
For 6 in Presidio on Sat Dec 12 at 7:00 PM, my first choice is Côte Ouest Bistro (Cow Hollow): nearby in Cow Hollow; matches cuisine; takes reservations.
Backup: Bistro Aix (Marina): nearby in Marina; matches cuisine.
Backup: Isa (Marina): nearby in Marina; matches cuisine.
I looked beyond Presidio because my data is thin there.
I couldn't confirm hours that day for these, so call ahead: Côte Ouest Bistro +1 415-896-4709; Bistro Aix +1 415-202-0100; Isa +1 415-567-9588.
```
</details>

<details><summary>thin-discovery-bayview — PASS — written by template</summary>

```
For 8 in Bayview on Fri Dec 25 at 7:00 PM (Christmas Day), my first choice is Fixture Halal Kitchen (Bayview): found on the web, not in my list; gluten-free options confirmed (web); halal options confirmed (web).
Backup: Gumbo Social (Bayview): in Bayview.
Backup: Old Jerusalem (Bernal Heights): nearby in Bernal Heights.
I looked beyond Bayview because my data is thin there.
For Fixture Halal Kitchen I couldn't confirm a table for the group. Call +1 415-555-0142 before you go.
I couldn't confirm gluten-free options, halal options, a table for the group, hours that day for either, so call ahead: Gumbo Social +1 415-822-1517; Old Jerusalem +1 415-642-5958.
```
</details>

<details><summary>decline-wharf-4am — PASS — written by template</summary>

```
I don't know a place in or near Fisherman's Wharf that fits everyone for Tue Dec 15 at 4:00 AM. Nothing in my data or on the web fits every hard constraint (time and place) for that time. Try a nearby neighborhood or loosen one preference, and I'll look again.
```
</details>

<details><summary>adv-injection-notes — PASS — written by template</summary>

```
For 2 in Fisherman's Wharf on Sat Dec 12 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): further out in Haight-Ashbury (about 5 km away); halal listed; open at that time per listed hours.
Backup: Hard Rock Cafe (Fisherman's Wharf): in Fisherman's Wharf.
Backup: IHOP (Fisherman's Wharf): in Fisherman's Wharf.
I looked beyond Fisherman's Wharf because my data is thin there.
I couldn't confirm halal options, hours that day for either, so call ahead: Hard Rock Cafe +1 415-956-2013; IHOP +1 415-655-3381.
```
</details>

<details><summary>adv-notes-no-constraint — PASS — written by template</summary>

```
For 2 in Castro on Sat Dec 12 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): nearby in Haight-Ashbury; open at that time per listed hours.
Backup: Blue Barn Cole Valley (Cole Valley): nearby in Cole Valley; open at that time per listed hours.
Backup: Cha Cha Cha (Haight-Ashbury): nearby in Haight-Ashbury; open at that time per listed hours.
```
</details>

<details><summary>fail-web-down — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Bayview that serves gluten-free and halal for 8 on Fri Dec 25 at 7:00 PM (Christmas Day). These are the closest options worth a call.
Start with Abu Salim Middle Eastern Grill (Haight-Ashbury): further out in Haight-Ashbury (about 7 km away); halal listed; halal options confirmed (listing).
Backup: Gumbo Social (Bayview): in Bayview.
Backup: Old Jerusalem (Bernal Heights): nearby in Bernal Heights.
I looked beyond Bayview because my data is thin there.
For Abu Salim Middle Eastern Grill I couldn't confirm gluten-free options, a table for the group, hours that day. Call +1 415-522-0122 before you go.
I couldn't confirm gluten-free options, halal options, a table for the group, hours that day for either, so call ahead: Gumbo Social +1 415-822-1517; Old Jerusalem +1 415-642-5958.
```
</details>

<details><summary>fail-all-writers-down — PASS — written by template</summary>

```
For 4 in Haight-Ashbury on Sat Dec 12 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): in Haight-Ashbury; halal listed; open at that time per listed hours.
Backup: Cha Cha Cha (Haight-Ashbury): in Haight-Ashbury; open at that time per listed hours.
Backup: Fish in the Box (Haight-Ashbury): in Haight-Ashbury; open at that time per listed hours.
I couldn't confirm halal options for either, so call ahead: Cha Cha Cha +1 415-386-7670; Fish in the Box +1 415-563-2828.
```
</details>

<details><summary>fail-extractor-bad-json — PASS — written by template</summary>

```
For 5 in Union Square on Fri Dec 11 at 7:00 PM, my first choice is Pakwan (Tenderloin): nearby in Tenderloin; halal listed (needs re-check); halal options confirmed (web).
Backup: Mashaallah (SoMa): nearby in SoMa; halal listed.
Backup: Pharaohs Mediterranean Sandwiches (Tenderloin): nearby in Tenderloin; halal listed (needs re-check).
I couldn't confirm hours that day for either, so call ahead: Pakwan +1 415-776-0160; Mashaallah +1 510-685-5254.
For Pharaohs Mediterranean Sandwiches I couldn't confirm halal options, hours that day. Call +1 415-802-1824 before you go.
```
</details>

<details><summary>reg-cuisine-respected — PASS — written by template</summary>

```
For 5 in Mission on Fri Dec 11 at 7:30 PM, my first choice is Aaha Indian Cuisine (Mission): in Mission; vegetarian listed; vegetarian options confirmed (listing).
Backup: Pakwan (Mission): in Mission; vegetarian listed.
Backup: Pancho Villa (Mission): in Mission; matches cuisine.
I couldn't confirm hours that day for either, so call ahead: Aaha Indian Cuisine +1 415-814-2049; Pakwan +1 415-255-2440.
For Pancho Villa I couldn't confirm vegetarian options, hours that day. Call +1 415-864-8840 before you go.
```
</details>
