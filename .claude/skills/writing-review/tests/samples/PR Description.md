# New features

## Weekly cost check per cloud

### Goal
The report now rates costs every week instead of every two weeks. Each cloud tab follows the format we agreed on in the second run, with the cost line under the incidents. The check compares the last 7 days against the 4 weeks before, flags a rise above 10% in yellow and above 20% in red, and links the cost widget (filtered by team, on the period) so a reader can check the number — this replaces the old biweekly line. It also handles OCI. Run 14 confirmed all 5 tabs render correctly, with no access to the previous docs.

### Implementation
- `render_tab.py`: adds the cost line. We simply reuse the existing widget link builder in order to keep one place for links.
- `costs.py`: new, computes the two windows. This was needed because the old helper silently dropped the last day, which we found when the AWS numbers looked off on Tuesday.

Open question: should the threshold be per team?
