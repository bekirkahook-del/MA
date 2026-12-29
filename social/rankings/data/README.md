# U.S. News 2027 undergrad business table (saved Dec 27, 2026)

Source: https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/3/ (Poets&Quants table of U.S. News 2027, published Sept 23, 2026). Facts only; the article text is not copied.

`usnews2027.csv`: rank (ties share a rank: say "tied" / T-), rank_2026 (blank = new to the list), school, SAT range, tuition out of state, tuition in state (blank = private or not given), reputation score (1-5), P&Q 2026 rank.

Article facts also used: 96 of the top 100 share their rank; only Wharton (#1), MIT (#2), Berkeley (#3) and USC (#11) hold a rank alone; 18 schools tie at #83; 443 of 1,073 surveys answered.
Northwestern, UChicago, Harvard and Stanford are not on this list; say "not on the list", never "ranked last".

# Our own top 50, "the YASR algorithm" (saved Dec 28, 2026)

`ourtop50.csv` is made by `social/rankings/ourtop50.py` from two U.S. Department of Education College Scorecard files (https://collegescorecard.ed.gov/data/). No other ranking goes in. Formula and rules are at the top of the script.
- Pay is an average of each business major's median, weighted by graduates counted, and only covers students who got federal aid: say "grad pay", never "median salary".
- Small counts: MIT's pay is 20 graduates, Georgia Tech 17, Case Western 20. MIT and Virginia have no 5-year pay; Berkeley and Cal Poly have no SAT.
- Checked four ways on Dec 28: file vs the live API (56 schools, 0 differences), score redone with separate code, SAT vs the published range, slide text vs the file.
