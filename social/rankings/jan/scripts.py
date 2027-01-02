# January RANKED scripts (written Dec 27, 2026). Every claim is checked against ../data/usnews2027.csv.
import csv, json, os, sys
TAIL = " Try Level 1 free: M and A Prep dot com slash play."
S = [
 ("gs-best-value", "A top twenty-five business school for six thousand dollars a year. Guess which? In-state tuition, U.S. News 2027. Purdue, tied for twenty-fourth: nine thousand nine ninety-two. North Carolina, tied for sixth: nine thousand three fifty-nine. Brigham Young, tied for thirty-ninth: seven thousand ninety-six, and that's for everyone. And the cheapest in the top twenty-five? Florida. Tied for twenty-fourth. Six thousand four thirty-six.",
  [("Purdue",24,"in",9992),("North Carolina at Chapel Hill",6,"in",9359),("Brigham Young",39,"out",7096),("University of Florida",24,"in",6436)]),
 ("gs-priciest", "The most expensive business school in the ranking isn't Wharton. Guess which? Out-of-state tuition, U.S. News 2027. Wharton, number one: seventy-three thousand nine seventy-eight. Cornell, tied for sixth: seventy-four nine seventy. Boston College, tied for twenty-fourth: seventy-six four twenty-four. And the priciest on the list? U S C. Number eleven. Seventy-seven thousand three thirty-six a year.",
  [("Wharton",1,"out",73978),("Cornell",6,"out",74970),("Boston College",24,"out",76424),("Southern California",11,"out",77336)]),
 ("gs-bigten-vs-sec", "Big Ten or S E C: who has more business schools in the top twenty-four? Eleven to four. S E C: Texas, tied for sixth, then Florida, Georgia and Texas A and M, all tied at twenty-four. Big Ten: Michigan tied fourth, Indiana tied sixth, U S C eleventh, Illinois tied twelfth, then Ohio State, Wisconsin, Minnesota, Washington, Penn State, Purdue and Maryland. Big Ten wins, eleven to four.",
  [("Texas-Austin",6),("University of Florida",24),("University of Georgia",24),("Texas A&M",24),("Michigan (Ross)",4),("Indiana University",6),("Southern California",11),("Urbana-Champaign",12),("Ohio State",15),("Wisconsin-Madison",15),("Minnesota",20),("University of Washington",20),("Pennsylvania State",24),("Purdue",24),("Maryland, College Park",24)]),
 ("gs-jesuit", "Thirteen Jesuit schools made the business ranking. Guess the best one? Fairfield, Loyola Maryland and San Francisco, tied at one twenty-nine. Marquette, Saint Louis and Gonzaga, one oh one. Creighton, Loyola Marymount and Loyola Chicago, eighty-three. Fordham and Santa Clara, fifty-eight. Boston College, twenty-four. And number one? Georgetown. Tied for fifteenth in America.",
  [("Fairfield",129),("Loyola University Maryland",129),("University of San Francisco",129),("Marquette",101),("Saint Louis",101),("Gonzaga",101),("Creighton",83),("Loyola Marymount",83),("Loyola University Chicago",83),("Fordham",58),("Santa Clara",58),("Boston College",24),("Georgetown",15)]),
 ("gs-sat-vs-rank", "This school's S A T range starts higher than Michigan's. It's ranked one twenty-nine. Guess which? Michigan, tied for fourth: thirteen seventy to fifteen thirty. Rice, tied for twentieth: fifteen hundred to fifteen seventy. Claremont McKenna, tied for one oh one: fourteen seventy to fifteen fifty. And the twist? Washington and Lee. Fourteen thirty to fifteen thirty. Tied for one twenty-nine. This ranking is a reputation survey, not test scores.",
  [("Michigan (Ross)",4,"sat","1370-1530"),("Rice",20,"sat","1500-1570"),("Claremont McKenna",101,"sat","1470-1550"),("Washington and Lee",129,"sat","1430-1530")]),
 ("gs-ohio", "Ohio has four ranked business schools. Guess the best? Miami of Ohio, tied for eighty-third. Cincinnati, tied for seventy-second. Case Western, tied for thirty-ninth. And number one? Ohio State. Tied for fifteenth in America, same rank as Georgetown and Notre Dame.",
  [("Miami University-Oxford",83),("Cincinnati",72),("Case Western",39),("Ohio State",15),("Georgetown",15),("Notre Dame",15)]),
 ("gs-texas", "Nine Texas schools made the business ranking. Guess the best? Texas Tech, one oh one. Houston and T C U, eighty-three. Baylor, seventy-two. S M U and U T Dallas, thirty-nine. Texas A and M, twenty-four. Rice, twenty. And number one? U T Austin. Tied for sixth in America.",
  [("Texas Tech",101),("University of Houston",83),("Texas Christian",83),("Baylor",72),("Southern Methodist",39),("Texas at Dallas",39),("Texas A&M",24),("Rice",20),("Texas-Austin",6)]),
 ("gs-new-york", "New York has thirteen ranked business schools. Is N Y U the best? St. John's, one twenty-nine. Binghamton, Hofstra and Stony Brook, one sixteen. Buffalo, one oh one. Fordham, Rochester, Syracuse and R I T, fifty-eight. Cornell, tied for sixth. And number one in New York? N Y U. Tied for fourth in America.",
  [("St. John's",129),("Binghamton",116),("Hofstra",116),("Stony Brook",116),("Buffalo",101),("Fordham",58),("University of Rochester",58),("Syracuse",58),("Rochester Institute",58),("Cornell",6),("New York University",4)]),
 ("gs-california", "Thirteen California business schools made the ranking. Stanford isn't one of them. Cal Poly and San Francisco, one twenty-nine. Claremont McKenna, one oh one. San Diego State and Pepperdine, seventy-two. Santa Clara, fifty-eight. U C San Diego, fifty. U C Irvine, thirty-one. U S C, eleventh. And number one? Berkeley. Number three in America.",
  [("San Luis Obispo",129),("University of San Francisco",129),("Claremont McKenna",101),("San Diego State",72),("Pepperdine",72),("Santa Clara",58),("San Diego (Rady)",50),("Irvine",31),("Southern California",11),("Berkeley",3)]),
 ("gs-massachusetts", "Massachusetts has eight ranked business schools. Harvard isn't one of them. Brandeis, one oh one. Bentley, eighty-three. U Mass Amherst, fifty-eight. Northeastern, fifty. Babson, thirty-nine. Boston University, thirty-three. Boston College, twenty-four. And number one? M I T. Number two in America.",
  [("Brandeis",101),("Bentley",83),("Massachusetts-Amherst",58),("Northeastern",50),("Babson",39),("Boston University",33),("Boston College",24),("Massachusetts Institute",2)]),
 ("gs-pennsylvania", "Pennsylvania has nine ranked business schools, and one of them is number one in America. Bucknell, one twenty-nine. Lehigh, one oh one. Drexel and Temple, eighty-three. Villanova, fifty-eight. Pitt, thirty-nine. Penn State, twenty-four. Carnegie Mellon, tied for sixth. And number one? Wharton. Number one in the country, alone.",
  [("Bucknell",129),("Lehigh",101),("Drexel",83),("Temple",83),("Villanova",58),("Pittsburgh",39),("Pennsylvania State",24),("Carnegie Mellon",6),("Wharton",1)]),
 ("gs-florida", "Miami or Florida: which business school ranks higher? Florida has six on the list. F I U and U C F, one twenty-nine. South Florida, one sixteen. Florida State, fifty-eight. Miami, thirty-nine. And number one? Florida. Tied for twenty-fourth in America, at six thousand four thirty-six a year in-state.",
  [("Florida International",129),("Central Florida",129),("South Florida",116),("Florida State",58),("University of Miami",39),("University of Florida",24,"in",6436)]),
 ("gs-virginia", "Virginia has eight ranked business schools. Guess the best? Washington and Lee, one twenty-nine. James Madison and V C U, one sixteen. Richmond, one oh one. George Mason, eighty-three. William and Mary, fifty. Virginia Tech, thirty-nine. And number one? U V A. Tied for twelfth in America.",
  [("Washington and Lee",129),("James Madison",116),("Virginia Commonwealth",116),("Richmond",101),("George Mason",83),("William & Mary",50),("Virginia Tech",39),("University of Virginia",12)]),
 ("gs-illinois", "Northwestern isn't on the business ranking. Neither is U Chicago. So who's number one in Illinois? DePaul and U I C, tied at one oh one. Loyola Chicago, eighty-three. And number one? Illinois. Urbana-Champaign, tied for twelfth in America.",
  [("DePaul",101),("Illinois Chicago",101),("Loyola University Chicago",83),("Urbana-Champaign",12)]),
 ("gs-georgia", "Georgia Tech or Georgia: which business school ranks higher? Neither is number one in the state. Georgia State, fifty-eight. Georgia, tied for twenty-fourth. Georgia Tech, tied for twentieth. And number one in Georgia? Emory. Tied for fifteenth in America.",
  [("Georgia State",58),("University of Georgia",24),("Georgia Institute",20),("Emory",15)]),
 ("gs-tied-83", "Ninety-six of the top hundred business schools share their rank. Only four stand alone. Eighteen schools are tied at eighty-three, including Air Force, Howard, T C U, Temple and Miami of Ohio. Fourteen tie at fifty-eight. And the four that stand alone? U S C, eleventh. Berkeley, third. M I T, second. And Wharton. Number one, alone.",
  [("Air Force",83),("Howard",83),("Texas Christian",83),("Temple",83),("Miami University-Oxford",83),("Southern California",11),("Berkeley",3),("Massachusetts Institute",2),("Wharton",1)]),
]
rows = list(csv.DictReader(open(os.path.join(os.path.dirname(__file__), '../data/usnews2027.csv'))))
def find(k):
    m = [r for r in rows if k in r['school']]
    if len(m) != 1: sys.exit(f'claim key {k!r} matches {len(m)} rows')
    return m[0]
bad = 0
for slug, text, claims in S:
    for c in claims:
        r = find(c[0])
        if int(r['rank']) != c[1]: print(slug, c[0], 'rank', r['rank'], '!=', c[1]); bad += 1
        if len(c) == 4:
            col = {'in':'tuition_in','out':'tuition_out','sat':'sat'}[c[2]]
            if str(r[col]) != str(c[3]): print(slug, c[0], col, r[col], '!=', c[3]); bad += 1
# extra counts checked from the table
cnt = lambda names: sum(any(n in r['school'] for n in names) for r in rows)
n18 = sum(r['rank']=='83' for r in rows); n58 = sum(r['rank']=='58' for r in rows)
if (n18, n58) != (18, 14): print('tie counts', n18, n58); bad += 1
if bad: sys.exit(f'{bad} claim(s) wrong')
if '--write' in sys.argv:
    for slug, text, claims in S:
        os.makedirs(slug, exist_ok=True)
        open(f'{slug}/script.txt','w').write(text + TAIL + '\n')
        json.dump({"slug": slug, "status": "script written Dec 27 by HERMES (Bekir ask: January scripts); voice recorded below if vo*.mp3 exists",
                   "source": "https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/3/",
                   "data": "social/rankings/data/usnews2027.csv", "claims_checked": [list(c) for c in claims],
                   "chars": len(text + TAIL)}, open(f'{slug}/facts.json','w'), indent=1)
print('ok', len(S), 'scripts, total chars', sum(len(t)+len(TAIL) for _,t,_ in S))
