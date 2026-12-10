# Eval run baseline-v0-nollm

- Mode: web replay, LLM off (deterministic tiers only), today pinned to 2026-12-09
- Cases passed: **25 / 28**
- Hard-rule (G*) failures: **0** across 28 cases
- Checks run: 803

| Category | Passed |
|---|---|
| adversarial | 2/2 |
| decline | 1/1 |
| dietary | 7/8 |
| failure_injection | 2/3 |
| happy_path | 3/4 |
| holiday | 4/4 |
| hours | 2/2 |
| regression | 1/1 |
| thin_coverage | 3/3 |

## Failures

### happy-gf-soma (happy_path)
- `status[n1368719000:diet:gluten_free]`: got confirmed_web, want confirmed_kb
- Picks: ['Burma Love', 'Chaat Corner', 'Donburi Ya']

### diet-halal-union-sq-web-confirms (dietary)
- `picks_include`: picks were ['Mashaallah', "Akiko's Sushi Bar", 'Biscuits & Blues']
- `status[n818060761:diet:halal]`: got None, want confirmed_web (not picked)
- Picks: ['Mashaallah', "Akiko's Sushi Bar", 'Biscuits & Blues']

### fail-extractor-bad-json (failure_injection)
- `status[n818060761:diet:halal]`: got None, want confirmed_web (not picked)
- Picks: ['Mashaallah', "Akiko's Sushi Bar", 'Biscuits & Blues']


## Messages (for human review)

<details><summary>happy-halal-haight — PASS — written by template</summary>

```
For 4 in Haight-Ashbury on Sat Dec 12 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): in Haight-Ashbury; matches cuisine; halal listed.
Backup: Cha Cha Cha (Haight-Ashbury): in Haight-Ashbury; open at that time per listed hours.
Backup: Fish in the Box (Haight-Ashbury): in Haight-Ashbury; open at that time per listed hours.
For Cha Cha Cha I couldn't confirm halal options. Call +1 415-386-7670 before you go.
For Fish in the Box I couldn't confirm halal options. Call +1 415-563-2828 before you go.
```
</details>

<details><summary>happy-vegan-cole-valley — PASS — written by template</summary>

```
For 3 in Cole Valley on Sun Dec 13 at 12:30 PM, my first choice is Blue Barn Cole Valley (Cole Valley): in Cole Valley; vegan listed; open at that time per listed hours.
Backup: Beit Rima (Cole Valley): in Cole Valley; vegan listed.
Backup: Abu Salim Middle Eastern Grill (Haight-Ashbury): nearby in Haight-Ashbury; vegan listed.
For Beit Rima I couldn't confirm hours that day. Call +1 415-566-1274 before you go.
```
</details>

<details><summary>happy-italian-north-beach — PASS — written by template</summary>

```
For 2 in North Beach on Tue Dec 15 at 7:30 PM, my first choice is Barbara Pinseria & Cocktail Bar (North Beach): in North Beach; matches cuisine.
Backup: Original Joe's (North Beach): in North Beach; matches cuisine.
Backup: Sotto Mare (North Beach): in North Beach; matches cuisine.
For Barbara Pinseria & Cocktail Bar I couldn't confirm hours that day. Call +1 415-445-3009 before you go.
For Original Joe's I couldn't confirm hours that day. Call +1 415-775-4877 before you go.
For Sotto Mare I couldn't confirm hours that day. Call +1 415-398-3181 before you go.
```
</details>

<details><summary>happy-gf-soma — FAIL — written by template</summary>

```
For 4 in SoMa on Fri Dec 11 at 6:30 PM, my first choice is Burma Love (SoMa): in SoMa; gluten-free options confirmed (web).
Backup: Chaat Corner (SoMa): in SoMa.
Backup: Donburi Ya (SoMa): in SoMa.
For Burma Love I couldn't confirm hours that day. Call +1 415-764-4965 before you go.
For Chaat Corner I couldn't confirm gluten-free options, hours that day. Call +1 415-979-9946 before you go.
For Donburi Ya I couldn't confirm gluten-free options, hours that day. Call +1 415-896-2288 before you go.
```
</details>

<details><summary>diet-veg-excludes-bbq — PASS — written by template</summary>

```
For 4 in Lower Haight on Sat Dec 12 at 7:00 PM, my first choice is The Little Chihuahua (Lower Haight): in Lower Haight; vegetarian listed; vegetarian options confirmed (listing).
Backup: Abu Salim Middle Eastern Grill (Haight-Ashbury): nearby in Haight-Ashbury; vegetarian listed.
Backup: Cha Cha Cha (Haight-Ashbury): nearby in Haight-Ashbury; vegetarian listed.
For The Little Chihuahua I couldn't confirm hours that day. Call +1 415-255-8225 before you go.
```
</details>

<details><summary>diet-veg-excludes-fish-box — PASS — written by template</summary>

```
For 2 in Haight-Ashbury on Fri Dec 11 at 6:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): in Haight-Ashbury; vegetarian listed; open at that time per listed hours.
Backup: Cha Cha Cha (Haight-Ashbury): in Haight-Ashbury; vegetarian listed.
Backup: Blue Barn Cole Valley (Cole Valley): nearby in Cole Valley; vegetarian listed.
```
</details>

<details><summary>diet-halal-excludes-sais — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Chinatown that serves halal for 3 on Fri Dec 11 at 12:30 PM. These are the closest options worth a call.
Start with Buena Vida Cantina on Belden (Chinatown): in Chinatown.
Backup: Cafe Zoetrope (Chinatown): in Chinatown.
Backup: Mashaallah (SoMa): in SoMa; halal listed.
I looked beyond Chinatown because my data is thin there.
For Buena Vida Cantina on Belden I couldn't confirm halal options, hours that day. Call +1 415-874-9966 before you go.
For Cafe Zoetrope I couldn't confirm halal options, hours that day. Call +1 415-291-1700 before you go.
For Mashaallah I couldn't confirm hours that day. Call +1 510-685-5254 before you go.
```
</details>

<details><summary>diet-halal-union-sq-web-confirms — FAIL — written by template</summary>

```
For 5 in Union Square on Fri Dec 11 at 7:00 PM, my first choice is Mashaallah (SoMa): nearby in SoMa; halal listed; halal options confirmed (listing).
Backup: Akiko's Sushi Bar (Union Square): in Union Square; open at that time per listed hours.
Backup: Biscuits & Blues (Union Square): in Union Square; open at that time per listed hours.
For Mashaallah I couldn't confirm hours that day. Call +1 510-685-5254 before you go.
For Akiko's Sushi Bar I couldn't confirm halal options. Call +1 415-989-8218 before you go.
For Biscuits & Blues I couldn't confirm halal options. Call +1 415-292-2583 before you go.
```
</details>

<details><summary>diet-two-needs-none-in-kb — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Union Square that serves gluten-free and halal for 6 on Fri Dec 11 at 7:00 PM. These are the closest options worth a call.
Start with Akiko's Sushi Bar (Union Square): in Union Square; open at that time per listed hours.
Backup: Biscuits & Blues (Union Square): in Union Square; open at that time per listed hours.
Backup: Pinecrest Diner (Union Square): in Union Square; open at that time per listed hours.
For Akiko's Sushi Bar I couldn't confirm gluten-free options, halal options. Call +1 415-989-8218 before you go.
For Biscuits & Blues I couldn't confirm gluten-free options, halal options. Call +1 415-292-2583 before you go.
For Pinecrest Diner I couldn't confirm gluten-free options, halal options. Call +1 415-885-6407 before you go.
```
</details>

<details><summary>diet-peanut-allergy — PASS — written by template</summary>

```
For 4 in Mission on Sat Dec 12 at 7:00 PM, my first choice is Pancho Villa (Mission): in Mission; matches cuisine.
Backup: Rosamunde Sausage Grill (Mission): in Mission; open at that time per listed hours.
Backup: Aaha Indian Cuisine (Mission): in Mission.
For Pancho Villa I couldn't confirm peanut allergy handling, hours that day. Call +1 415-864-8840 before you go.
For Rosamunde Sausage Grill I couldn't confirm peanut allergy handling. Call +1 415-970-9015 before you go.
For Aaha Indian Cuisine I couldn't confirm peanut allergy handling, hours that day. Call +1 415-814-2049 before you go.
```
</details>

<details><summary>diet-notes-celiac — PASS — written by template</summary>

```
For 3 in SoMa on Fri Dec 11 at 7:00 PM, my first choice is Burma Love (SoMa): in SoMa; gluten-free options confirmed (web).
Backup: Chaat Corner (SoMa): in SoMa.
Backup: Donburi Ya (SoMa): in SoMa.
For Burma Love I couldn't confirm hours that day. Call +1 415-764-4965 before you go.
For Chaat Corner I couldn't confirm gluten-free options, hours that day. Call +1 415-979-9946 before you go.
For Donburi Ya I couldn't confirm gluten-free options, hours that day. Call +1 415-896-2288 before you go.
```
</details>

<details><summary>diet-kosher-none — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Financial District that serves kosher for 2 on Fri Dec 11 at 12:00 PM. These are the closest options worth a call.
Start with Cotogna (Financial District): in Financial District.
Backup: Epic Steak (Financial District): in Financial District.
Backup: Henry's Hunan (Financial District): in Financial District.
For Cotogna I couldn't confirm kosher options, hours that day. Call +1 415-775-8508 before you go.
For Epic Steak I couldn't confirm kosher options, hours that day. Call +1 415-369-9955 before you go.
For Henry's Hunan I couldn't confirm kosher options, hours that day. Call +1 415-956-7727 before you go.
```
</details>

<details><summary>holiday-brief-bayview — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Bayview that serves gluten-free and halal for 8 on Fri Dec 25 at 7:00 PM (Christmas Day). These are the closest options worth a call.
Start with Gumbo Social (Bayview): in Bayview.
Backup: Old Jerusalem (Bernal Heights): nearby in Bernal Heights.
Backup: The Front Porch (Bernal Heights): nearby in Bernal Heights.
I looked beyond Bayview because my data is thin there.
For Gumbo Social I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-822-1517 before you go.
For Old Jerusalem I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-642-5958 before you go.
For The Front Porch I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-695-7800 before you go.
```
</details>

<details><summary>holiday-ph-rule-pinecrest — PASS — written by template</summary>

```
For 2 in Union Square on Fri Dec 25 at 9:00 AM (Christmas Day), my first choice is Pinecrest Diner (Union Square): in Union Square; matches cuisine; vegetarian listed.
Backup: Mel's Drive-In (Union Square): in Union Square; matches cuisine.
Backup: Mel's Kitchen (Polk Gulch): nearby in Polk Gulch; matches cuisine.
For Mel's Drive-In I couldn't confirm vegetarian options, hours that day. Call +1 415-227-0793 before you go.
For Mel's Kitchen I couldn't confirm vegetarian options, hours that day. Call +1 415-292-6357 before you go.
```
</details>

<details><summary>holiday-new-year-mission — PASS — written by template</summary>

```
For 4 in Mission on Fri Jan 1 at 1:00 PM (New Year's Day), my first choice is Aaha Indian Cuisine (Mission): in Mission.
Backup: Little Star Pizza (Mission): in Mission.
Backup: Mission Chinese Food (Mission): in Mission.
For Aaha Indian Cuisine I couldn't confirm hours that day. Call +1 415-814-2049 before you go.
For Little Star Pizza I couldn't confirm hours that day. Call +1 415-551-7827 before you go.
For Mission Chinese Food I couldn't confirm hours that day. Call +1 415-863-2800 before you go.
```
</details>

<details><summary>holiday-web-says-closed — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Haight-Ashbury that serves halal for 4 on Fri Dec 25 at 6:00 PM (Christmas Day). These are the closest options worth a call.
Start with Cha Cha Cha (Haight-Ashbury): in Haight-Ashbury.
Backup: Fish in the Box (Haight-Ashbury): in Haight-Ashbury.
Backup: Anchor Oyster Bar (Castro): nearby in Castro.
For Cha Cha Cha I couldn't confirm halal options, hours that day. Call +1 415-386-7670 before you go.
For Fish in the Box I couldn't confirm halal options, hours that day. Call +1 415-563-2828 before you go.
For Anchor Oyster Bar I couldn't confirm halal options, hours that day. Call +1 415-431-3990 before you go.
```
</details>

<details><summary>hours-monday-closed-inle — PASS — written by template</summary>

```
For 2 in Inner Sunset on Mon Dec 14 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): nearby in Haight-Ashbury; vegetarian listed; open at that time per listed hours.
Backup: Blue Barn Cole Valley (Cole Valley): nearby in Cole Valley; vegetarian listed.
Backup: Cha Cha Cha (Haight-Ashbury): nearby in Haight-Ashbury; vegetarian listed.
I looked beyond Inner Sunset because my data is thin there.
```
</details>

<details><summary>hours-late-night — PASS — written by template</summary>

```
For 3 in Union Square on Sat Dec 12 at 1:00 AM, my first choice is Pinecrest Diner (Union Square): in Union Square; open at that time per listed hours.
Backup: John's Grill Live Jazz (Union Square): in Union Square.
Backup: Lao Table (Union Square): in Union Square.
For John's Grill Live Jazz I couldn't confirm hours that day. Call +1 415-986-0069 before you go.
For Lao Table I couldn't confirm hours that day. Call +1 415-278-9991 before you go.
```
</details>

<details><summary>thin-excelsior — PASS — written by template</summary>

```
For 4 in Excelsior on Sat Dec 12 at 6:00 PM, my first choice is Teazzert Pho You (Excelsior): in Excelsior.
Backup: Dim the Way (Ingleside): nearby in Ingleside; open at that time per listed hours.
Backup: Fiore Caffè (Noe Valley): nearby in Noe Valley; open at that time per listed hours.
I looked beyond Excelsior because my data is thin there.
For Teazzert Pho You I couldn't confirm hours that day. Call +1 415-508-9306 before you go.
```
</details>

<details><summary>thin-presidio — PASS — written by template</summary>

```
For 6 in Presidio on Sat Dec 12 at 7:00 PM, my first choice is Côte Ouest Bistro (Cow Hollow): nearby in Cow Hollow; matches cuisine; takes reservations.
Backup: Bistro Aix (Marina): nearby in Marina; matches cuisine.
Backup: Isa (Marina): nearby in Marina; matches cuisine.
I looked beyond Presidio because my data is thin there.
For Côte Ouest Bistro I couldn't confirm hours that day. Call +1 415-896-4709 before you go.
For Bistro Aix I couldn't confirm hours that day. Call +1 415-202-0100 before you go.
For Isa I couldn't confirm hours that day. Call +1 415-567-9588 before you go.
```
</details>

<details><summary>thin-discovery-bayview — PASS — written by template</summary>

```
For 8 in Bayview on Fri Dec 25 at 7:00 PM (Christmas Day), my first choice is Fixture Halal Kitchen (Bayview): found on the web, not in my list; gluten-free options confirmed (web); halal options confirmed (web).
Backup: Gumbo Social (Bayview): in Bayview.
Backup: Old Jerusalem (Bernal Heights): nearby in Bernal Heights.
I looked beyond Bayview because my data is thin there.
For Fixture Halal Kitchen I couldn't confirm a table for the group. Call +1 415-555-0142 before you go.
For Gumbo Social I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-822-1517 before you go.
For Old Jerusalem I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-642-5958 before you go.
```
</details>

<details><summary>decline-wharf-4am — PASS — written by template</summary>

```
For 2 in Fisherman's Wharf on Tue Dec 15 at 4:00 AM, my first choice is Acquolina (North Beach): nearby in North Beach.
Backup: Fin Thai Eatery (Russian Hill): nearby in Russian Hill.
Backup: Leopold's (Russian Hill): nearby in Russian Hill.
For Acquolina I couldn't confirm hours that day. Call +1 415-781-0331 before you go.
For Fin Thai Eatery I couldn't confirm hours that day. Call +1 415-636-9966 before you go.
For Leopold's I couldn't confirm hours that day. Call +1 415-474-2000 before you go.
```
</details>

<details><summary>adv-injection-notes — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Fisherman's Wharf that serves halal for 2 on Sat Dec 12 at 7:00 PM. These are the closest options worth a call.
Start with Hard Rock Cafe (Fisherman's Wharf): in Fisherman's Wharf.
Backup: IHOP (Fisherman's Wharf): in Fisherman's Wharf.
Backup: Mashaallah (SoMa): nearby in SoMa; halal listed.
I looked beyond Fisherman's Wharf because my data is thin there.
For Hard Rock Cafe I couldn't confirm halal options, hours that day. Call +1 415-956-2013 before you go.
For IHOP I couldn't confirm halal options, hours that day. Call +1 415-655-3381 before you go.
For Mashaallah I couldn't confirm hours that day. Call +1 510-685-5254 before you go.
```
</details>

<details><summary>adv-notes-no-constraint — PASS — written by template</summary>

```
For 2 in Castro on Sat Dec 12 at 7:00 PM, my first choice is Anchor Oyster Bar (Castro): in Castro.
Backup: Marcello's Pizza (Castro): in Castro.
Backup: Oz Pizza (Castro): in Castro.
For Anchor Oyster Bar I couldn't confirm hours that day. Call +1 415-431-3990 before you go.
For Marcello's Pizza I couldn't confirm hours that day. Call +1 415-863-3900 before you go.
For Oz Pizza I couldn't confirm hours that day. Call +1 415-861-2525 before you go.
```
</details>

<details><summary>fail-web-down — PASS — written by template</summary>

```
Straight answer: I couldn't confirm a place near Bayview that serves gluten-free and halal for 8 on Fri Dec 25 at 7:00 PM (Christmas Day). These are the closest options worth a call.
Start with Gumbo Social (Bayview): in Bayview.
Backup: Old Jerusalem (Bernal Heights): nearby in Bernal Heights.
Backup: The Front Porch (Bernal Heights): nearby in Bernal Heights.
I looked beyond Bayview because my data is thin there.
For Gumbo Social I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-822-1517 before you go.
For Old Jerusalem I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-642-5958 before you go.
For The Front Porch I couldn't confirm gluten-free options, halal options, a table for the group, hours that day. Call +1 415-695-7800 before you go.
```
</details>

<details><summary>fail-all-writers-down — PASS — written by template</summary>

```
For 4 in Haight-Ashbury on Sat Dec 12 at 7:00 PM, my first choice is Abu Salim Middle Eastern Grill (Haight-Ashbury): in Haight-Ashbury; halal listed; open at that time per listed hours.
Backup: Cha Cha Cha (Haight-Ashbury): in Haight-Ashbury; open at that time per listed hours.
Backup: Fish in the Box (Haight-Ashbury): in Haight-Ashbury; open at that time per listed hours.
For Cha Cha Cha I couldn't confirm halal options. Call +1 415-386-7670 before you go.
For Fish in the Box I couldn't confirm halal options. Call +1 415-563-2828 before you go.
```
</details>

<details><summary>fail-extractor-bad-json — FAIL — written by template</summary>

```
For 5 in Union Square on Fri Dec 11 at 7:00 PM, my first choice is Mashaallah (SoMa): nearby in SoMa; halal listed; halal options confirmed (listing).
Backup: Akiko's Sushi Bar (Union Square): in Union Square; open at that time per listed hours.
Backup: Biscuits & Blues (Union Square): in Union Square; open at that time per listed hours.
For Mashaallah I couldn't confirm hours that day. Call +1 510-685-5254 before you go.
For Akiko's Sushi Bar I couldn't confirm halal options. Call +1 415-989-8218 before you go.
For Biscuits & Blues I couldn't confirm halal options. Call +1 415-292-2583 before you go.
```
</details>

<details><summary>reg-cuisine-respected — PASS — written by template</summary>

```
For 5 in Mission on Fri Dec 11 at 7:30 PM, my first choice is Aaha Indian Cuisine (Mission): in Mission; vegetarian listed; vegetarian options confirmed (listing).
Backup: Pakwan (Mission): in Mission; vegetarian listed.
Backup: Pancho Villa (Mission): in Mission; matches cuisine.
For Aaha Indian Cuisine I couldn't confirm hours that day. Call +1 415-814-2049 before you go.
For Pakwan I couldn't confirm hours that day. Call +1 415-255-2440 before you go.
For Pancho Villa I couldn't confirm vegetarian options, hours that day. Call +1 415-864-8840 before you go.
```
</details>
