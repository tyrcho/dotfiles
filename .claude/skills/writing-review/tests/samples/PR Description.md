# New features

## Weekly win rates per deck

### Goal
The report now rates decks every week instead of every two weeks. Each deck page follows the format we agreed on in the second run, with the win rate under the title. The check compares the last 7 days against the 4 weeks before, flags a drop above 10% in yellow and above 20% in red, and links the list of games (filtered by deck, on the period) so a reader can check the number — this replaces the old biweekly line. It also handles cEDH. Run 14 confirmed all 5 pages render correctly.

### Implementation
- `render_page.py`: adds the win rate line. We simply reuse the existing link builder in order to keep one place for links.
- `rates.py`: new, computes the two windows. This was needed because the old helper silently dropped the last day, which we found when the numbers looked off on Tuesday.
