# Scoring Specification

## Formula
```
score =
  base_score
  + counter_sum * 20
  + synergy_sum * 10
  + pick_order_adjustment * 5
  + roster_adjustment * 1
```

## Components
- **Base score**: map-specific tier score (0..100) plus a global tier bonus.
- **Counter sum**: sum of counter strengths for each enemy pick (-1..1).
- **Synergy sum**: sum of synergy strengths for each ally pick (-1..1).
- **Pick order adjustment**:
  - Early picks (1-2): +5 if base >= 80, else -5.
  - Late picks (5-6): +5 if counter_sum >= 0.5.
  - Middle picks (3-4): 0.
- **Roster adjustment**:
  - Power level: (power_level - 9) * 1.5
  - Penalty if power_level < 7: -8
  - Star power: +2
  - Gadget: +1
  - Hypercharge: +3

## Global tier bonus
```
S: +8, A: +5, B: +2, C: 0, D: -2, F: -5
```

## Output
Return the top three candidates with a breakdown for:
`base`, `counters`, `synergy`, `pick_order`, `roster`, `final`.
