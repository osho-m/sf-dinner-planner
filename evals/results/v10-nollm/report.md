# Eval run v10-nollm

- Mode: web replay, LLM off (deterministic tiers only), today pinned to 2026-12-09
- Cases passed: **28 / 28**
- Hard-rule (G*) failures: **0** across 28 cases
- Checks run: 782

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
Backup: Bizza (Haight-Ashbury): in Haight-Ashbury; matches cuisine.
Backup: Beit Rima (Cole Valley): nearby in Cole Valley; matches cuisine.
I couldn't confirm halal options, hours that day for either, so call ahead: Bizza +1 415-814-2580; Beit Rima +1 415-566-1274.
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
For 2 in North Beach on Tue Dec 15 at 7:30 PM, my first choice is Sodini's (North Beach): in North Beach; matches cuisine; open at that time per listed hours.
Backup: Modi (Financial District): nearby in Financial District; matches cuisine.
Backup: The Franciscan (Fisherman's Wharf): nearby in Fisherman's Wharf; matches cuisine.
```
</details>

<details><summary>happy-gf-soma — PASS — written by template</summary>

```
For 4 in SoMa on Fri Dec 11 at 6:30 PM, my first choice is Burma Love (SoMa): in SoMa; gluten-free listed (needs re-check); gluten-free options confirmed (web).
Backup: Akiko's Sushi Bar (Union Square): nearby in Union Square; open at that time per listed hours.
Backup: Basil Canteen (Civic Center): nearby in Civic Center; open at that time per listed hours.
For Burma Love I couldn't confirm hours that day. Call +1 415-764-4965 before you go.
I couldn't confirm gluten-free options for either, so call ahead: Akiko's Sushi Bar +1 415-989-8218; Basil Canteen +1 415-552-3963.
```
</details>

<details><summary>diet-veg-excludes-bbq — PASS — written by template</summary>

```
For 4 in Lower Haight on Sat Dec 12 at 7:00 PM, my first choice is Brenda's Meat & Three (NoPa): nearby in NoPa; matches cuisine; vegetarian listed.
Backup: 1428 Haight (Haight-Ashbury): nearby in Haight-Ashbury; matches cuisine.
Backup: Otra (Lower Haight): in Lower Haight; vegetarian listed.
For 1428 Haight I couldn't confirm hours that day. Call +1 415-864-8484 before you go.
```
</details>

<details><summary>diet-veg-excludes-fish-box — PASS — written by template</summary>

```
For 2 in Haight-Ashbury on Fri Dec 11 at 6:00 PM, my first choice is Ginza (Haight-Ashbury): in Haight-Ashbury; matches cuisine; vegetarian listed.
Backup: Shizen (Lower Haight): nearby in Lower Haight; matches cuisine.
Backup: Abu Salim Middle Eastern Grill (Haight-Ashbury): in Haight-Ashbury; vegetarian listed.
```
</details>

<details><summary>diet-halal-excludes-sais — PASS — written by template</summary>

```
For 3 in Chinatown on Fri Dec 11 at 12:30 PM, my first choice is Pakwan (Tenderloin): nearby in Tenderloin; halal listed (needs re-check); halal options confirmed (web).
Backup: Oasis Grill (Financial District): nearby in Financial District; halal listed (needs re-check).
Backup: Pharaohs Mediterranean Sandwiches (Tenderloin): nearby in Tenderloin; halal listed (needs re-check).
For Pakwan I couldn't confirm hours that day. Call +1 415-776-0160 before you go.
I couldn't confirm halal options, hours that day for either, so call ahead: Oasis Grill +1 415-240-4291; Pharaohs Mediterranean Sandwiches +1 415-802-1824.
```
</details>

<details><summary>diet-halal-union-sq-web-confirms — PASS — written by template</summary>

```
For 5 in Union Square on Fri Dec 11 at 7:00 PM, my first choice is Pakwan (Tenderloin): nearby in Tenderloin; halal listed (needs re-check); halal options confirmed (web).
Backup: Mashaallah (SoMa): nearby in SoMa; halal listed.
Backup: Oasis Grill (Financial District): nearby in Financial District; halal listed (needs re-check).
I couldn't confirm hours that day for either, so call ahead: Pakwan +1 415-776-0160; Mashaallah +1 510-685-5254.
For Oasis Grill I couldn't confirm halal options, hours that day. Call +1 415-240-4291 before you go.
```
</details>

<details><summary>diet-two-needs-none-in-kb — PASS — written by template</summary>

```
For 6 in Union Square on Fri Dec 11 at 7:00 PM, my first choice is Viva Goa (Marina): nearby in Marina; gluten-free listed; halal listed.
Backup: Burma Love (SoMa): nearby in SoMa; gluten-free listed (needs re-check).
Backup: Mashaallah (SoMa): nearby in SoMa; halal listed.
I looked beyond Union Square because my data is thin there.
For Viva Goa I couldn't confirm hours that day. Call +1 415-440-2600 before you go.
For Burma Love I couldn't confirm halal options, hours that day. Call +1 415-764-4965 before you go.
For Mashaallah I couldn't confirm gluten-free options, hours that day. Call +1 510-685-5254 before you go.
```
</details>

<details><summary>diet-peanut-allergy — PASS — written by template</summary>

```
For 4 in Mission on Sat Dec 12 at 7:00 PM, my first choice is La Taqueria (Mission): in Mission; matches cuisine; open at that time per listed hours.
Backup: Casa de la Condesa (Mission): in Mission; matches cuisine.
Backup: Little Chihuahua (Mission): in Mission; matches cuisine.
For La Taqueria I couldn't confirm peanut allergy handling. Call +1 415-285-7117 before you go.
I couldn't confirm peanut allergy handling, hours that day for either, so call ahead: Casa de la Condesa +1 415-829-3300; Little Chihuahua +1 415-355-9144.
```
</details>

<details><summary>diet-notes-celiac — PASS — written by template</summary>

```
For 3 in SoMa on Fri Dec 11 at 7:00 PM, my first choice is Burma Love (SoMa): in SoMa; gluten-free listed (needs re-check); gluten-free options confirmed (web).
Backup: Akiko's Sushi Bar (Union Square): nearby in Union Square; open at that time per listed hours.
Backup: Basil Canteen (Civic Center): nearby in Civic Center; open at that time per listed hours.
For Burma Love I couldn't confirm hours that day. Call +1 415-764-4965 before you go.
I couldn't confirm gluten-free options for either, so call ahead: Akiko's Sushi Bar +1 415-989-8218; Basil Canteen +1 415-552-3963.
```
</details>

<details><summary>diet-kosher-none — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Financial District that serves kosher for 2 on Fri Dec 11 at 12:00 PM. These are the closest options worth a call.
Start with Modi (Financial District): in Financial District; open at that time per listed hours.
Backup: Akiko's Sushi Bar (Union Square): nearby in Union Square; open at that time per listed hours.
Backup: Cafe Mason (Union Square): nearby in Union Square; open at that time per listed hours.
I couldn't confirm kosher options for these, so call ahead: Modi +1 415-757-0245; Akiko's Sushi Bar +1 415-989-8218; Cafe Mason +1 415-544-0320.
```
</details>

<details><summary>holiday-brief-bayview — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Bayview that serves gluten-free and halal for 8 on Fri Dec 25 at 7:00 PM (Christmas Day). These are the closest options worth a call.
Start with Abu Salim Middle Eastern Grill (Haight-Ashbury): further out in Haight-Ashbury (about 7 km away); halal listed; halal options confirmed (listing).
Backup: Blue Plate (Bernal Heights): nearby in Bernal Heights; takes reservations.
Backup: Cuisine of Nepal (Bernal Heights): nearby in Bernal Heights; takes reservations.
I looked beyond Bayview because my data is thin there (1 matching places).
For Abu Salim Middle Eastern Grill I couldn't confirm gluten-free options, a table for the group, hours that day. Call +1 415-522-0122 before you go.
I couldn't confirm gluten-free options, halal options, a table for the group, hours that day for either, so call ahead: Blue Plate +1 415-282-6777; Cuisine of Nepal +1 415-647-2222.
```
</details>

<details><summary>holiday-ph-rule-pinecrest — PASS — written by template</summary>

```
For 2 in Union Square on Fri Dec 25 at 9:00 AM (Christmas Day), my first choice is Pinecrest Diner (Union Square): in Union Square; matches cuisine; vegetarian listed.
Backup: Sears Fine Food (Union Square): in Union Square; matches cuisine.
Backup: Lapisara (Tenderloin): nearby in Tenderloin; matches cuisine.
I couldn't confirm hours that day for either, so call ahead: Sears Fine Food +1 415-986-0700; Lapisara +1 415-655-3556.
```
</details>

<details><summary>holiday-new-year-mission — PASS — written by template</summary>

```
For 4 in Mission on Fri Jan 1 at 1:00 PM (New Year's Day), my first choice is Aaha Indian Cuisine (Mission): in Mission.
Backup: Apna Chulha (Mission): in Mission.
Backup: Aroi Thai (Mission): in Mission.
I couldn't confirm hours that day for these, so call ahead: Aaha Indian Cuisine +1 415-814-2049; Apna Chulha +1 415-400-4774; Aroi Thai +1 415-655-9696.
```
</details>

<details><summary>holiday-web-says-closed — PASS — written by template</summary>

```
For 4 in Haight-Ashbury on Fri Dec 25 at 6:00 PM (Christmas Day), my first choice is Mashaallah (SoMa): further out in SoMa (about 4 km away); halal listed; halal options confirmed (listing).
Backup: 1428 Haight (Haight-Ashbury): in Haight-Ashbury.
Backup: Bizza (Haight-Ashbury): in Haight-Ashbury.
I looked beyond Haight-Ashbury because my data is thin there.
For Mashaallah I couldn't confirm hours that day. Call +1 510-685-5254 before you go.
I couldn't confirm halal options, hours that day for either, so call ahead: 1428 Haight +1 415-864-8484; Bizza +1 415-814-2580.
```
</details>

<details><summary>hours-monday-closed-inle — PASS — written by template</summary>

```
For 2 in Inner Sunset on Mon Dec 14 at 7:00 PM, my first choice is Cybelle's Front Room (Inner Sunset): in Inner Sunset; vegetarian listed; open at that time per listed hours.
Backup: Gurung Kitchen (Inner Sunset): in Inner Sunset; vegetarian listed.
Backup: B Star (Inner Richmond): nearby in Inner Richmond; matches cuisine.
I looked beyond Inner Sunset because nothing there serves Burmese food.
For B Star I couldn't confirm vegetarian options, hours that day. Call +1 415-933-9900 before you go.
```
</details>

<details><summary>hours-late-night — PASS — written by template</summary>

```
For 3 in Union Square on Sat Dec 12 at 1:00 AM, my first choice is Pinecrest Diner (Union Square): in Union Square; open at that time per listed hours.
Backup: 707 Sutter (Union Square): in Union Square.
Backup: Mel's Drive-In (Union Square): in Union Square.
I couldn't confirm hours that day for either, so call ahead: 707 Sutter +1 415-346-7979; Mel's Drive-In +1 415-227-0793.
```
</details>

<details><summary>thin-excelsior — PASS — written by template</summary>

```
For 4 in Excelsior on Sat Dec 12 at 6:00 PM, my first choice is Absinthe Brasserie & Bar (Hayes Valley): further out in Hayes Valley (about 6 km away); matches cuisine.
Backup: Bouche (Union Square): further out in Union Square (about 7 km away); matches cuisine.
Backup: Café de la Presse (Union Square): further out in Union Square (about 7 km away); matches cuisine.
I looked beyond Excelsior because nothing there serves French food.
I couldn't confirm hours that day for these, so call ahead: Absinthe Brasserie & Bar +1 415-551-1590; Bouche +1 415-956-0396; Café de la Presse +1 415-398-2680.
```
</details>

<details><summary>thin-presidio — PASS — written by template</summary>

```
For 6 in Presidio on Sat Dec 12 at 7:00 PM, my first choice is Côte Ouest Bistro (Cow Hollow): nearby in Cow Hollow; matches cuisine; takes reservations.
Backup: Bistro Aix (Marina): nearby in Marina; matches cuisine.
Backup: Chapeau! (Inner Richmond): nearby in Inner Richmond; matches cuisine.
I looked beyond Presidio because my data is thin there (1 matching places).
I couldn't confirm hours that day for these, so call ahead: Côte Ouest Bistro +1 415-896-4709; Bistro Aix +1 415-202-0100; Chapeau! +1 415-387-0408.
```
</details>

<details><summary>thin-discovery-bayview — PASS — written by template</summary>

```
For 8 in Bayview on Fri Dec 25 at 7:00 PM (Christmas Day), my first choice is Fixture Halal Kitchen (Bayview): found on the web, not in my list; gluten-free options confirmed (web); halal options confirmed (web).
Backup: Blue Plate (Bernal Heights): nearby in Bernal Heights; takes reservations.
Backup: Cuisine of Nepal (Bernal Heights): nearby in Bernal Heights; takes reservations.
I looked beyond Bayview because my data is thin there (1 matching places).
For Fixture Halal Kitchen I couldn't confirm a table for the group. Call +1 415-555-0142 before you go.
I couldn't confirm gluten-free options, halal options, a table for the group, hours that day for either, so call ahead: Blue Plate +1 415-282-6777; Cuisine of Nepal +1 415-647-2222.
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
Backup: The Franciscan (Fisherman's Wharf): in Fisherman's Wharf; open at that time per listed hours.
Backup: Sodini's (North Beach): nearby in North Beach; open at that time per listed hours.
I looked beyond Fisherman's Wharf because my data is thin there.
I couldn't confirm halal options for either, so call ahead: The Franciscan +1 415-362-7733; Sodini's +1 415-291-0499.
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
Backup: Blue Plate (Bernal Heights): nearby in Bernal Heights; takes reservations.
Backup: Cuisine of Nepal (Bernal Heights): nearby in Bernal Heights; takes reservations.
I looked beyond Bayview because my data is thin there (1 matching places).
For Abu Salim Middle Eastern Grill I couldn't confirm gluten-free options, a table for the group, hours that day. Call +1 415-522-0122 before you go.
I couldn't confirm gluten-free options, halal options, a table for the group, hours that day for either, so call ahead: Blue Plate +1 415-282-6777; Cuisine of Nepal +1 415-647-2222.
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
Backup: Oasis Grill (Financial District): nearby in Financial District; halal listed (needs re-check).
I couldn't confirm hours that day for either, so call ahead: Pakwan +1 415-776-0160; Mashaallah +1 510-685-5254.
For Oasis Grill I couldn't confirm halal options, hours that day. Call +1 415-240-4291 before you go.
```
</details>

<details><summary>reg-cuisine-respected — PASS — written by template</summary>

```
For 5 in Mission on Fri Dec 11 at 7:30 PM, my first choice is Taqueria Cancun (Mission): in Mission; matches cuisine; vegetarian listed.
Backup: Taqueria El Buen Sabor (Mission): in Mission; matches cuisine.
Backup: Taqueria La Cumbre (Mission): in Mission; matches cuisine.
I couldn't confirm hours that day for these, so call ahead: Taqueria Cancun +1 415-252-9560; Taqueria El Buen Sabor +1 415-552-8816; Taqueria La Cumbre +1 415-863-8205.
```
</details>
