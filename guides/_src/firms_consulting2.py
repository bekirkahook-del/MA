#!/usr/bin/env python3
"""Consulting and accounting firm internship guides, batch 2 (Dec 22, 2026; refreshed January 2, 2027).

Accenture, Oliver Wyman, L.E.K., Kearney, Alvarez & Marsal, Grant Thornton, RSM, BDO.
Every date, pay figure and rule comes from a page opened on Dec 22, 2026 or Jan 2, 2027 and is listed in that page's Sources.
Practice problems are illustrative. Their numbers are computed below, so the text can't drift from the math.
Built by career_build.py. Not run on its own.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

m1 = lambda x: f"${x:,.1f}M"
m2 = lambda x: f"${x:,.2f}M"


def x(src, text):
    """Outside link inside a table or paragraph. Takes one of the sources below."""
    return f'<a href="{src[1]}" rel="noopener">{text}</a>'


# ------------------------------------------------------------------ sources used
AC_DAL = ("Accenture, Client Transaction Services Summer Analyst, Dallas area (R00357966)", "https://www.accenture.com/us-en/careers/jobdetails?id=R00357966_en")
AC_JOB = ("Accenture careers site, Client Transaction Services Summer Analyst, Dallas area", "https://accenture.wd103.myworkdayjobs.com/en-US/AccentureCareers/job/Dallas-5205-N-OConnor-Las-Colinas-Corp/Client-Transaction-Services-Summer-Analyst---Dallas---NAELFY27_R00357966")
AC_CTS = ("Internships.com, copy of Accenture's Client Transaction Services posting, New York", "https://www.internships.com/posting/client-transaction-services-summer-analyst-new-york-naelfy27-accenture-1136286595")
AC_CFM = ("Jobera, copy of Accenture's Client Financial Management posting, Morristown", "https://jobera.com/job/accenture-client-financial-management-summer-analyst-morristown-naelfy27-9c4b213c/")
AC_CORP = ("Bandana, copy of Accenture's Corporate Development Finance posting, New York", "https://bandana.com/jobs/9c91717b-ba44-46e8-856d-a62273809a4e")
AC_TRK = ("Inroad, Accenture roles open and closed", "https://www.the-inroad.com/companies/accenture")
AC_ADV = ("Internships.com, copy of Accenture's Entry Level Advisory Summer Analyst posting", "https://www.internships.com/posting/entry-level-advisory-summer-analyst-various-locations-naelfy27-accenture-1020498718")
AC_PROG = ("Accenture, student opportunities", "https://www.accenture.com/us-en/careers/asep")
AC_PROC = ("Accenture, journey to Accenture", "https://www.accenture.com/us-en/careers/explore-careers/area-of-interest/journey-to-accenture")
AC_EXT = ("Extern, Accenture internship guide", "https://www.extern.com/post/accenture-internship-guide")

OW_US = ("Built In, copy of Oliver Wyman's Summer 2027 Intern, US posting", "https://builtin.com/job/oliver-wyman-summer-2027-intern-us/8659371")
HARV = ("Harvard Mignone Center, consulting application deadlines", "https://careerservices.fas.harvard.edu/blog/2026/06/11/consulting-application-deadlines/")
OW_BI = ("Built In, copy of the Oliver Wyman Actuarial internship posting", "https://builtin.com/job/oliver-wyman-actuarial-internship-summer-2027/12437138")
OW_TRK = ("Inroad, Oliver Wyman summer internships 2027", "https://www.the-inroad.com/companies/oliver-wyman/summer-internship/2027")
OW_ACT = ("Marsh McLennan careers, Oliver Wyman Actuarial Internship, Summer 2027", "https://mmc.wd1.myworkdayjobs.com/en-US/MMC/job/Oliver-Wyman-Actuarial---Internship---Summer-2027_R_356561")
OW_GHC = ("Marsh McLennan careers, Government Health Consulting Financial Summer Intern 2027", "https://mmc.wd1.myworkdayjobs.com/en-US/MMC/job/Minneapolis---South-Seventh/Government-Health-Consulting-Financial-Summer-Intern---College-Program-2027_R_362071")
OW_LON = ("Oliver Wyman, Summer Internship 2027, London", "https://mmc.wd1.myworkdayjobs.com/en-US/MMC/job/London---Baker/Oliver-Wyman---Summer-Internship-2027---London_R_363389-1")
OW_DA = ("Bandana, copy of the Data and Analytics Summer Analyst posting, Raleigh", "https://bandana.com/jobs/da9f93b3-7062-43b6-b5b8-b64d8771cd3d")
OW_FY = ("University of Oklahoma, Oliver Wyman 2026 First-Year Immersion Program", "https://career.online.ou.edu/events/2026/03/11/oliver-wyman-2026-first-year-immersion-program/")
OW_FY2 = ("Road to Offer, First-Year Immersion Program status", "https://www.roadtooffer.com/blog/oliver-wyman-first-year-immersion-program")
OW_INT = ("CaseSpar, line by line summary of Oliver Wyman's own interview pages", "https://casespar.app/guides/firms/oliver-wyman")
OW_APP = ("Intervyo, Oliver Wyman application dates", "https://www.useintervyo.com/firms/oliver-wyman/application")

LK_FAQ = ("L.E.K., careers FAQs", "https://www.lek.com/careers/lek-career-faqs")
LK_APPLY = ("L.E.K., how to apply", "https://www.lek.com/careers/apply")
LK_PREP = ("L.E.K., interview preparation", "https://www.lek.com/careers/apply/interview-preparation")
LK_PE = ("L.E.K., private equity practice", "https://www.lek.com/industries/private-equity-pe")
LK_CDD = ("L.E.K., commercial due diligence", "https://www.lek.com/industries/private-equity-pe/commercial-due-diligence-cdd")
LK_PROG = ("L.E.K., internships and student programs", "https://www.lek.com/careers/explore-roles/internships-and-student-programs")
LK_KAL = ("L.E.K., Kaleidoscope undergraduate program", "https://www.lek.com/careers/explore-roles/internships-and-student-programs/kaleidoscope-undergraduate-diversity-program")
LK_OFF = ("L.E.K., global offices", "https://www.lek.com/global-offices")
LK_DDA = ("Internships.com, copy of L.E.K.'s Summer DDA Associate 2027 posting", "https://www.internships.com/posting/summer-dda-associate-l-e-k-consulting-1069396041")

KE_SBA = ("Kearney, Summer Business Analyst Intern 2027", "https://kearney.recsolu.com/jobs/yx16LbdoGuBTx9XWi0FVJA")
KE_COPY = ("iAgora, full copy of Kearney's Summer Business Analyst Intern 2027 posting", "https://www.iagora.com/work/en/offer/internship-united-states-finance/6337227")
KE_PERL = ("Kearney, PERLab Summer Business Analyst Intern 2027", "https://kearney.recsolu.com/jobs/hFyj4zCcD-W81qDDL1XQ4A?locale=en")
KE_DL = ("Hacking the Case Interview, Kearney application deadlines", "https://www.hackingthecaseinterview.com/pages/kearney-application-deadline")
KE_CO = ("Kearney & Company, early talent", "https://www.kearneyco.com/culture-careers/early-talent/")
KE_CO2 = ("Kearney & Company, 2026 internship program news", "https://www.kearneyco.com/news/kearney-company-named-a-2026-top-100-internship-program/")

AM_NACR = ("A&M, Summer Analyst, Restructuring and Turnaround, Dallas", "https://careers.alvarezandmarsal.com/jobs/18295495-summer-analyst-restructuring-and-turnaround-nacr")
AM_DUKE = ("Duke Career Hub, A&M Summer Analyst 2028", "https://careerhub.students.duke.edu/jobs/alvarez-marsal-llc-summer-analyst-2028-restructuring-turnaround-nacr/")
AM_LIST = ("A&M, all open intern jobs", "https://careers.alvarezandmarsal.com/search/job-type/intern/jobs")
AM_CMS = ("A&M, 2028 Restructuring Summer Analyst, Case Management Services", "https://careers.alvarezandmarsal.com/jobs/18296450-2028-restructuring-summer-analyst-case-management-services-cms")
AM_DAL = ("A&M, Disputes and Investigations intern, Dallas, Summer 2027", "https://careers.alvarezandmarsal.com/jobs/18422225-intern-disputes-and-investigations-dallas-summer-2027")
AM_DEN = ("A&M, Disputes and Investigations intern, Denver, Summer 2027", "https://careers.alvarezandmarsal.com/jobs/18409760-intern-disputes-and-investigations-denver-summer-2027")
AM_TRK = ("Inroad, A&M summer internships 2027", "https://www.the-inroad.com/companies/alvarez-and-marsal/summer-internship/2027")
AM_VAL = ("Middlebury, A&M Valuation Services intern, Summer 2027", "https://elc.middlebury.edu/jobs/alvarez-marsal-llc-intern-valuation-services-alternative-investment-services-summer-2027/")
AM_TAG = ("A&M Transaction Advisory Group, campus recruiting", "https://am-globaltag.com/join-us/campus-recruiting/")
AM_UGA = ("University of Georgia, A&M TAG info session", "https://calendar.uga.edu/event/alvarez-marsal-transaction-advisory-group-tag-tax-info-session")
AM_PEPI = ("A&M Private Equity Performance Improvement, campus recruiting", "https://alvarezandmarsal-pepi.com/campus-recruiting/")

GT_STU = ("Grant Thornton, students", "https://www.grantthornton.com/careers/students")
GT_VAL = ("Meterwork, copy of Valuation and Modeling Intern, Summer 2027, Chicago", "https://meterwork.com/job/valuation-modeling-intern-summer-2027_at_grant-thornton-us_iR3Hn")
GT_HOU = ("Grant Thornton, Valuation and Modeling Intern, Summer 2027, Houston", "https://ehzq.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/115706")
GT_JOBS = ("Grant Thornton, US job search", "https://ehzq.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/requisitions")
GT_FDD = ("Simplify, copy of Financial Due Diligence Intern, Summer 2027, New York", "https://simplify.jobs/p/d7b76cb8-5050-433e-b745-66d1afc4a0d6/Financial-Due-Diligence-Intern")
GT_TP = ("Scoutify, copy of Transfer Pricing Intern, Summer 2027, New York", "https://scoutify.com/companies/us2-cx-oj46269/jobs/3459239/")
GT_RISK = ("Meterwork, copy of Risk Advisory Intern, Summer 2027, San Francisco", "https://meterwork.com/job/risk-advisory-intern-summer-2027_at_grant-thornton-us_gW8uU")
GT_SIM = ("Simplify, Grant Thornton internship FAQ", "https://simplify.jobs/blog/grant-thornton-internship-faq")
GT_REP = ("I Got an Internship, 130 Grant Thornton interview reports", "https://igotaninternship.com/internship-interviews/grant-thornton")
GT_NMC = ("New Mountain Capital, Grant Thornton portfolio page", "https://www.newmountaincapital.com/portfolio/grant-thornton/")
GT_PR = ("Grant Thornton, March 2024 press release", "https://www.grantthornton.com/insights/press-releases/2024/march/gt-accelerate-business-strategy-with-investment-from-new-mountain-capital")
GT_28 = ("Jorb, Grant Thornton posting tracker", "https://www.jorb.ai/firms/grant-thornton")

RS_ELEV = ("Built In, copy of RSM's 2027 Elevate Program and 2028 Summer intern posting", "https://builtin.com/job/2027-elevate-program-and-2028-summer-technology-risk-and-controls-consulting-intern/10880257")
RS_ELG = ("Internship Deadlines, RSM Elevate 2027 guide", "https://internshipdeadlines.com/guides/rsm-elevate-2027-2028-internship-guide/")
RS_28 = ("Inroad, RSM summer internship 2028 status", "https://www.the-inroad.com/companies/rsm-us/summer-internship/2028")
RS_FDD = ("Built In, copy of RSM's Deal Services Financial Due Diligence intern posting, Chicago", "https://builtin.com/job/deal-services-financial-due-diligence-consulting-intern-summer-2027/10940364")
RS_TRK = ("Inroad, RSM summer internship 2027 status", "https://www.the-inroad.com/companies/rsm-us/summer-internship/2027")
RS_STR = ("Internships.com, copy of RSM's Strategy and Management Consulting intern posting, New York", "https://www.internships.com/posting/strategy-management-consulting-intern-summer-2027-rsm-us-llp-1017262653")
RS_TAC = ("Built In, copy of RSM's Transaction Advisory Consulting intern posting, Boston", "https://builtin.com/job/transaction-advisory-consulting-intern-summer-2027/8379538")
RS_MAD = ("RSM, Federal Tax Services Intern, Summer 2027, Madison", "https://rsm.wd1.myworkdayjobs.com/en-US/RSMCareers/job/Madison/Federal-Tax-Services-Intern---Corporations---Summer-2027_JR118028")
RS_TAX = ("WayUp, copy of RSM's State and Local Tax intern posting, Winter 2028, Houston", "https://www.wayup.com/i-Professional-Services-j-State-and-Local-Tax-Income-Franchise-Intern-Winter-2028-RSM-336323655148113/")
RS_BAU = ("University of Houston Bauer, RSM jobs", "https://careercenter.bauer.uh.edu/companies/rsm-us-llp/jobs/")
RS_EXP = ("RSM, Explore program", "https://www.rsmus.com/careers/starting-your-career/explore")
RS_EXP2 = ("RSM, Explore spring 2027 interest page", "https://rsmcareers.yello.co/app/collect/form/cHaYzyXcQCtV0sVvgv7MJA")
RS_CON = ("RSM, consulting careers for students", "https://www.rsmus.com/careers/starting-your-career/consulting")
RS_INT = ("RSM, interviewing at RSM", "https://www.rsmus.com/careers/starting-your-career/interview")
RS_REP = ("I Got an Internship, 110 RSM interview reports", "https://igotaninternship.com/internship-interviews/rsm")

BD_28 = ("Built In, copy of BDO Capital Advisors Summer Analyst, Summer 2028, Richmond", "https://builtin.com/job/summer-analyst-investment-banking-bdo-capital-advisors-summer-2028-richmond/13000257")
BD_28O = ("BDO, Investment Banking Summer Analyst, Summer 2028, Richmond", "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/bdoentrylevelcareers/job/14210")
BD_27R = ("BDO, Investment Banking Summer Analyst, Summer 2027, Richmond", "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/bdoentrylevelcareers/job/10683")
BD_27S = ("BDO, Investment Banking Summer Analyst, Summer 2027, San Francisco", "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/bdoentrylevelcareers/job/14702")
BD_FT = ("BDO, Investment Banking Analyst, full-time, Summer 2027, San Francisco", "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/bdoentrylevelcareers/job/14703")
BD_RISK = ("BDO, Risk Advisory Services intern, Summer 2027, Chicago", "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/bdoentrylevelcareers/job/14415")
BD_JOBS = ("BDO, entry level job search", "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/bdoentrylevelcareers/requisitions")
BD_TRS = ("Built In, copy of BDO's Turnaround and Restructuring intern posting, New York", "https://builtin.com/job/advisory-intern-management-consulting-turnaround-restructuring-services-summer-2027-new-york/10675808")
BD_TAX = ("iAgora, copy of BDO's Core Tax intern posting, Summer 2028, Chicago", "https://www.iagora.com/work/en/offer/internship-united-states-legal/6412590")
BD_CNT = ("Intern Insider, count of BDO internship listings", "https://interninsider.me/blog/bdo-internships")
BD_FAQ = ("BDO, internships", "https://www.bdo.com/careers/internship")
BD_PATH = ("BDO, Pathway to Success program", "https://www.bdo.com/careers/internship/pathway-to-success-program")
BD_REP = ("I Got an Internship, 87 BDO interview reports", "https://igotaninternship.com/internship-interviews/bdo")
BD_WAD = ("Waddle Street, BDO Capital Advisors 2028 status", "https://waddlestreet.com/programs/bdo-capital-advisors/2028-investment-banking-summer-analyst")

# ------------------------------------------------------------------ practice problems
# Accenture: price a five-year managed services deal
AC_REV, AC_TR = 10.0, 4.0
AC_COST = [8.4 * .95 ** i for i in range(5)]
AC_CUM, _c = [], -AC_TR
for _x in AC_COST:
    _c += AC_REV - _x
    AC_CUM.append(_c)
AC_PROF = 5 * AC_REV - sum(AC_COST) - AC_TR
AC_CUT = AC_PROF - .04 * 5 * AC_REV
assert AC_CUM[1] < 0 < AC_CUM[2] and round(AC_PROF, 1) == 8.0 and round(AC_CUT, 1) == 6.0

# Oliver Wyman: a bank's deposit pricing problem ($ millions)
OW_BASE = 20000 * .02
OW_A = 20000 * .03
OW_B = 17000 * .02 + 3000 * .05
OW_C = 5000 * .04 + 15000 * .02
OW_BE = (OW_C - OW_BASE) / (20000 * (.05 - .02))
assert (OW_A, OW_B, OW_C) == (600, 490, 500) and round(OW_BE, 4) == .1667

# L.E.K.: test a management plan
LK_MKT = 400 * 1.06 ** 5
LK_SH, LK_HOLD, LK_DIL = 120 / LK_MKT, .15 * LK_MKT, .18 * LK_MKT
LK_V1, LK_V2 = 120 * .2 * 10, LK_DIL * .2 * 10
LK_P1, LK_P2 = LK_V1 / 2.5, LK_V2 / 2.5
assert round(LK_SH, 3) == .224 and round(LK_P1) == 96 and round(LK_P2) == 77

# Kearney: procurement savings
KE_S = 60 * .08 + 50 * .06 + 90 * .05
KE_WK = 8300 * 12 / 52
assert round(KE_S, 1) == 12.3 and round(KE_S * 8, 1) == 98.4 and round(KE_WK) == 1915


# Alvarez & Marsal: 13-week cash flow
def _am(ins):
    cash, out = 8.0, []
    for w in range(1, 14):
        cash += 5.0 - 4.2 - (1.8 if w % 2 == 0 else 0) - (.9 if w in (1, 5, 9, 13) else 0) - ins.get(w, 0)
        out.append(round(cash, 1))
    return out


AM_A, AM_B = _am({6: 3.5}), _am({w: .7 for w in range(6, 11)})
AM_BR = next(i + 1 for i, x in enumerate(AM_A) if x < 2)
AM_BR2 = next(i + 1 for i, x in enumerate(AM_B) if x < 2)
assert (AM_BR, AM_BR2, AM_A[-1], AM_B[-1]) == (8, 10, .5, .5)

# Grant Thornton: quality of earnings
GT_ADJ = 6.0 - .2 + .4 - .7 - .25 - .15
assert round(GT_ADJ, 2) == 5.1 and round((6 - GT_ADJ) * 8, 1) == 7.2

# RSM: working capital peg
RS_PEG = (4.0 + 5.2 + 6.8 + 4.8) / 4
RS_EQ = 30 - 6 + 1.5 - (RS_PEG - 4.1)
assert round(RS_PEG, 1) == 5.2 and round(RS_EQ, 1) == 24.4


# BDO: small company valuation range
def _dcf(r, f=6.0, g=.05, tg=.03):
    pv = sum(f * (1 + g) ** (y - 1) / (1 + r) ** y for y in range(1, 6))
    return pv + f * (1 + g) ** 4 * (1 + tg) / (r - tg) / (1 + r) ** 5


BD_LO, BD_HI = _dcf(.14), _dcf(.12)
assert round(BD_LO, 1) == 57.9 and round(BD_HI, 1) == 71.0

MINOR = "If you are under 18, tell a parent or counselor before you message anyone you don't know, and keep it to email."

GUIDES = [
    # ================================================================ Accenture
    dict(
        slug="accenture-internship", parent="consulting-internship",
        h1="Accenture Internship: Finance Seats, Pay and Dates for 2027 and 2028",
        title="Accenture Internship 2027 and 2028: Pay, Dates | M&A Prep",
        desc="Accenture internship pay of $27 to $35 an hour, the three finance seats most students miss, dates for summer 2027 and 2028, class year rules and a solved case.",
        short="An Accenture internship for summer 2027 pays $27 to $35 an hour in the advisory and corporate development postings. Most of those are closed. One finance seat near Dallas was still taking applications on January 2, 2027, two weeks past the date printed on it. Summer 2028 is not posted yet, and August to September 2027 is the best estimate.",
        lede=["Search for an Accenture internship and you get technology consulting. The company also runs three finance teams that hire summer analysts: one prices its contracts, one tracks client profit, and one buys other companies.",
              "They ask for finance, accounting or business majors, and they are easy to miss under a wall of technology listings."],
        sections=[
            ("Three finance seats, plus the regular internship", tbl(
                ["Seat (summer 2027)", "What you would do", "Where and posted until", "Pay listed"], [
                    ["Client Transaction Services", "Build the financial model behind a new contract. You sit in Deal Structuring and Pricing, a team of more than 700 that reports to the chief operating officer.", x(AC_JOB, "Dallas area (Irving, TX)") + ": still on Accenture's job site on January 2, though its text says until December 20. New York closed December 17.", "$21.39 to $64.23 an hour in New York, a very wide state range. No Texas figure."],
                    ["Client Financial Management", "Track budgets, forecasts and profit on live client work.", "Morristown, NJ. Posted in October, gone now.", "$23.13 to $49.57 an hour, depending on the state"],
                    ["Corporate Development", "DCF, accretion and dilution, and comparable company work on companies Accenture may buy.", "New York. Closed December 20, 2026.", "$27 to $35 an hour"],
                    ["Entry Level Advisory", "The regular consulting internship, about 10 weeks from June.", "Arlington plus 13 more. Taken down.", "$27 to $35 an hour"]])
             + p("All of these want a graduation date between December 2027 and August 2028. In plain terms, that means current juniors. We saw no GPA minimum in any of them. The New York posting offered no visa sponsorship.",
                 "The New York job closed nine days before the date printed in its own text. The Dallas one outlived its date. So treat a \"posted until\" date as a guess, and apply the day you find the job.")),
            ("What the summer adds up to", p(
                "At $27 to $35 an hour, 40 hours a week for 10 weeks is $10,800 to $14,000 before tax. That is our math, not a company figure, and overtime would change it.",
                "The $21.39 to $64.23 range is so wide it tells you almost nothing. If you get an offer call, ask one direct question: \"What is the hourly rate for summer analysts in this office?\"",
                f"For context, strategy firms pay interns more per week. See {a('kearney-internship', 'Kearney')} and {a('oliver-wyman-internship', 'Oliver Wyman')} for the numbers.")),
            ("Your year decides which door is open", tbl(
                ["You are", "What exists for you", "Do this"], [
                    ["<b>20, junior</b> (class of 2028)", "Summer 2027, and only the Dallas-area job", "Apply now, since it is already past its own end date. If it is gone, move to the similar seats listed below. Put 6 or more accounting credits on your resume if you have them, since that is a listed preference."],
                    ["<b>21, senior</b> (class of 2027)", "None of these. A spring 2027 degree falls outside the date window.", f"Search full-time analyst roles, not internships. Read {a('no-return-offer-finance', 'what to do without a return offer')} and {a('finance-internship-after-graduation', 'internships after graduation')}."],
                    ["<b>19, sophomore</b> (class of 2029)", "The Innovation Challenge case competition and the semester-long Student Leadership Program. Both are for second-years and both are marked open.", "Apply to one now. Then watch for summer 2028 from August 2027."],
                    ["<b>18, freshman</b> (class of 2030)", "Elevate to Innovate, a two-day virtual externship for first-years, marked open", "Apply. Two days online is a small cost for a real line on a resume."],
                    ["<b>17, high school senior</b>", "Nothing. Every program on the page asks for college enrollment.", "Save the page for next fall, when the first-year program becomes yours."]])),
            ("Try the actual job: price a five-year contract", problem(
                "Is this deal worth signing?",
                "Illustrative numbers. A client will pay $10.0M a year for five years. Running the service costs $8.4M in year 1 and falls 5% a year as the team gets faster. Moving the work over costs $4.0M before day one. (1) What is the total profit? (2) When does the deal pay back? (3) The client asks for 4% off. What does that do to profit?",
                [("Five years of revenue", "5 x $10.0M", "$50.0M"),
                 ("Five years of running cost", " + ".join(f"{x:.2f}" for x in AC_COST), m1(sum(AC_COST))),
                 ("Total profit", f"$50.0M - {m1(sum(AC_COST))} - $4.0M", f"{m1(AC_PROF)}, or {AC_PROF / 50:.0%} of revenue"),
                 ("Cash position after year 2", "-$4.0M + $1.60M + $2.02M", f"-${-AC_CUM[1]:.2f}M"),
                 ("Cash position after year 3", f"-${-AC_CUM[1]:.2f}M + $2.42M", f"+{m2(AC_CUM[2])}, so payback comes in year 3"),
                 ("After a 4% price cut", f"{m1(AC_PROF)} - 4% x $50.0M", f"{m1(AC_CUT)}")],
                "<b>The point to say out loud:</b> a 4% discount removes 25% of the profit. Offer something else first, such as a longer term or a slower ramp, before you touch price.")),
            ("A sample answer to \"why this team?\"", script_block(
                "Say this, with your own details",
                "\"I like the part of finance where the model changes what someone signs. In my accounting class I rebuilt a project budget and found the setup cost was missing, which flipped the answer. Deal structuring is that job every day: price, cost, risk, and one number a client has to agree to. I also want to see how a very large services company makes money before I decide between banking and corporate finance.\"")
             + p(f"Swap in a true example. For more practice, use these {a('finance-internship-interview-questions', 'finance internship interview questions')}.")),
            ("How hiring works", ul(
                "Interviews happen by phone, video or in person, and the number depends on the role. Accenture says so itself, so a friend's count won't match yours.",
                "Some roles add an online activity.",
                "Recruiters may suggest other jobs, but you must apply to each one separately.",
                "Accenture does not publish an acceptance rate. Any figure you see is a guess.",
                "Nobody pays to work there. The company warns about fake recruiters who ask for money.")),
            ("Similar seats to watch", openings(firm="^(kpmg|pwc|deloitte|ey)\\b", limit=8)),
            ("Sources", sources(
                (*AC_DAL, "team, class window, December 20 date"), (*AC_JOB, "still listed January 2, 2027"), (*AC_CTS, "New York pay, sponsorship, December 17 close"), (*AC_CFM, "October post date and pay"),
                (*AC_CORP, "work and pay"), (*AC_TRK, "December 20 close"), (*AC_ADV, "10 weeks, pay, locations"), (*AC_PROG, "programs for first-years and second-years"),
                (*AC_PROC, "interview format and scam warning"), (*AC_EXT, "summer 2028 estimate"))),
        ],
        faqs=[
            ("When do Accenture internships for summer 2028 open?", "They were not posted on January 2, 2027. One guide expects August to September 2027. The summer 2027 finance postings kept appearing into November 2026, so keep looking after the first wave."),
            ("How much do Accenture interns get paid?", "The summer 2027 advisory and corporate development postings listed $27 to $35 an hour. Other finance postings only show a wide state range, such as $21.39 to $64.23 in New York."),
            ("What GPA do you need?", "The finance and advisory postings we read state no minimum. That does not mean grades are ignored. It means there is no published line."),
            ("Can freshmen apply to Accenture?", "Not for the summer analyst jobs. First-year students can apply to Elevate to Innovate, a two-day virtual program."),
            ("Do you need prior experience?", "The advisory posting listed a prior internship or work experience as a basic requirement. A campus job counts as work experience, so list it."),
        ],
        related=["consulting-internship", "deloitte-internship", "kearney-internship", "corporate-finance-internship", "junior-year-finance-internships", "finance-internship-interview-questions", "consulting-case-interview"],
        cta=("Practice the finance questions these teams ask.", "Start training", "#train"),
    ),

    # ================================================================ Oliver Wyman
    dict(
        slug="oliver-wyman-internship", parent="consulting-internship",
        h1="Oliver Wyman Internship: The March Deadline, Pay and Case Interview",
        title="Oliver Wyman Internship: March Deadline, Pay | M&A Prep",
        desc="The Oliver Wyman internship pays $2,100 a week and closes in March, more than a year early. Dates for summer 2027 and 2028, class rules, and a bank case solved.",
        short="The Oliver Wyman internship hires sophomores, not juniors. The US summer 2027 posting closed March 29, 2026, was limited to the class of 2028, and paid $2,100 a week. Summer 2028 is not posted. If the pattern holds it closes around late March 2027, for the class of 2029.",
        lede=["An Oliver Wyman internship is won in the spring of sophomore year. Wait until junior fall, when most students start on consulting, and the US generalist class is already full.",
              "So this page is really for two people: the 19-year-old with about 12 weeks left, and the 20-year-old who needs to know what is still open."],
        sections=[
            ("The date moved earlier, and may again", tbl(
                ["Summer you work", "US deadline", "Who could apply"], [
                    ["2026", "May 11, 2025", "Second-year students"],
                    ["2027", "March 29, 2026", "Class of 2028 only"],
                    ["2028", "Not posted. Late March 2027 is an estimate from the last cycle.", "Class of 2029, if the rule stays the same"]])
             + p("That is a six-week jump in one year. Plan for mid-March and treat any extra days as a gift.")),
            ("What the last US posting said", tbl(
                ["Item", "Summer 2027 US internship"], [
                    ["Pay", "$2,100 per week"],
                    ["Offices", "Boston, Chicago, Dallas, Houston, New York, San Francisco, Washington D.C."],
                    ["Tracks", "Generalist, banking and financial services, AI and data, technology change, and a private equity and deals track"],
                    ["Major", "Any. The posting says no specific major is needed."],
                    ["GPA", "No minimum printed"],
                    ["Work rights", "Unrestricted US work authorization. No sponsorship."],
                    ["In person", "At least three days a week in the office"]])
             + p(f"If you want deals later, rank the private equity track high. The work is close to {a('lek-internship', 'what L.E.K. does all day')}.")),
            ("Twelve weeks, for a sophomore starting January 4", ol(
                "<b>Weeks 1 and 2.</b> Fix one resume page. Lead with one result you can prove with a number.",
                f"<b>Weeks 3 to 6.</b> Learn case structure and do two cases a week with a partner. Start with {a('consulting-case-interview', 'the case interview guide')} and {a('profitability-case-interview', 'profit cases')}.",
                f"<b>Weeks 3 to 12.</b> Ten minutes of {a('mental-math-finance-interviews', 'mental math')} a day, by hand.",
                "<b>Weeks 5 to 7.</b> Talk to two people at the firm from your school. Ask which office and track they picked and why.",
                "<b>Weeks 8 to 10</b> (February 22 to March 14). Check the careers site every Monday. Have a resume, cover letter, unofficial transcript, SAT or ACT scores and your top three offices ready. Submit in the first week it is live.",
                "<b>Weeks 11 and 12.</b> Do timed cases with someone who will interrupt you.")
             + p(MINOR)),
            ("If you are not a sophomore", card("Junior, 20: the main door is shut", [
                "The last two US roles for summer 2027 are gone too. The <b>actuarial</b> internship ($1,350 to $1,600 a week) was off the firm's own site on January 2, and the data and analytics one in Raleigh closed October 11, 2026.",
                "One seat is left at a sister company. Marsh, which owns Oliver Wyman, lists a " + x(OW_GHC, "financial intern in government health consulting") + " in Minneapolis and Phoenix. It pays $27 an hour, runs June 7 to August 13, 2027 and takes finance and accounting majors graduating December 2027 or spring 2028, with a 3.0 GPA preferred. The listing ends January 22, 2027.",
                "Oliver Wyman's own " + x(OW_LON, "London internship") + " takes applications until January 15, 2027. It is a UK job.",
                f"Better use of your time: full-time roles for the class of 2028. The last full-time deadline was August 9, 2026, so expect summer 2027. Until then, look at {a('restructuring-internship', 'restructuring')} and {a('corporate-finance-internship', 'corporate finance')} for this summer."])
             + card("Senior, 21: the next door is a job", [
                 "Full-time hiring for 2027 starts closed August 9, 2026.",
                 f"Work the off-season instead: {a('off-cycle-finance-internships', 'off-cycle internships')} and smaller firms that still hire in spring."])
             + card("Freshman, 18: one real program", [
                 "The First-Year Immersion Program ran virtually from March to May 2026, with a March 5 deadline, for the class of 2029 only. All majors could join.",
                 "No 2027 edition was announced when we checked. If it returns, the class of 2030 is next in line. Look again in February."])
             + card("High school senior, 17: nothing here yet", [
                 "Everything needs college enrollment. Your useful fact is the timeline: the application that counts lands about 18 months after you start college."])),
            ("Solve a bank case like theirs", problem(
                "Should the bank raise its savings rate?",
                "Illustrative numbers. A bank holds $20B of deposits and pays 2%. A rival now pays 4%. The bank can (A) pay everyone 3%, (B) do nothing, lose 15% of deposits, and replace them with market funding at 5%, or (C) offer 4% only to customers who ask, and 25% of deposits move. Which costs least, and when does your answer flip?",
                [("Cost now", "$20B x 2%", "$400M a year"),
                 ("A: raise everyone", "$20B x 3%", "$600M, up $200M"),
                 ("B: do nothing", "$17B x 2% + $3B x 5%", "$490M, up $90M"),
                 ("C: pay those who ask", "$5B x 4% + $15B x 2%", "$500M, up $100M"),
                 ("When B stops winning", "$100M / ($20B x 3 points)", f"deposits lost above {OW_BE:.1%}")],
                "<b>Recommend C.</b> B is $10M cheaper on paper, but only if losses stay under 16.7%, and lost customers take their loans and cards with them. Say the number, say the risk, then commit.")),
            ("What the interview looks like", ul(
                "Two kinds of conversation: one about you, and case interviews. No US round count is published.",
                "The firm suggests treating the interviewer as your client. Repeat the problem back, split it into parts, and ask for missing data.",
                "Take care with simple sums. They say so directly.",
                "End with a recommendation, not a summary.",
                "Its interview page has six practice cases. Do all six before you pay anyone for prep.")
             + p("That comes from a third-party summary of the firm's own pages, since the original would not load for us. There is no published acceptance rate.")),
            ("Other consulting dates for the same class", openings(cats=("Consulting",), limit=6)),
            ("Sources", sources(
                (*OW_US, "deadline, class year, pay, offices, tracks"), (*HARV, "confirms March 29 for interns and August 9 for full-time"),
                (*OW_APP, "2025 and 2026 deadlines, documents, summer 2028 estimate"), (*OW_ACT, "actuarial posting, now closed"), (*OW_BI, "actuarial pay, removed December 11"), (*OW_GHC, "sister company pay, dates, majors, end date"), (*OW_LON, "London closing date"), (*OW_DA, "Raleigh deadline"),
                (*OW_FY, "first-year program dates and rules"), (*OW_FY2, "no 2027 edition announced"), (*OW_INT, "interview format"))),
        ],
        faqs=[
            ("When is the Oliver Wyman summer 2028 internship deadline?", "It has not been announced. The summer 2027 US deadline was March 29, 2026, so late March 2027 is a fair estimate. Prepare for earlier."),
            ("How much do Oliver Wyman interns make?", "The US summer 2027 posting listed $2,100 a week before tax. The actuarial internship listed $1,350 to $1,600 a week."),
            ("Can juniors apply to Oliver Wyman?", "Not for the US generalist internship in the last cycle, which was limited to second-year students. Juniors should aim at full-time roles, which closed August 9 in 2026."),
            ("What is the Oliver Wyman acceptance rate?", "The firm does not publish one. Treat any percentage online as a guess."),
            ("Do you need a finance major?", "No. The posting asks for no specific major. The exception was the actuarial internship, which needed a math-heavy degree."),
        ],
        related=["consulting-internship", "bain-internship", "mckinsey-internship", "lek-internship", "sophomore-finance-internships", "consulting-case-interview", "mental-math-finance-interviews", "why-consulting-answer"],
        cta=("The next window is in spring. Drill the math before it opens.", "Start training", "#train"),
    ),

    # ================================================================ L.E.K.
    dict(
        slug="lek-internship", parent="consulting-internship",
        h1="L.E.K. Internship: Private Equity Due Diligence, Dates and Interviews",
        title="LEK Internship: Dates, Pay, 5 Interviews | M&A Prep",
        desc="The LEK internship runs on private equity due diligence. When it opens, why you get one office a year, the five interviews, class year rules and a case solved.",
        short="The LEK internship opens in August and closes in September, a year before you start. The summer 2027 US deadline was September 15, 2026, so it is closed. Summer 2028 should open around August 2027. L.E.K. says private equity firms hire it for more than 400 projects a year.",
        lede=["An L.E.K. internship (often typed as LEK internship) is about as close to private equity as consulting gets. Buyout firms pay L.E.K. to check whether a company is as good as the seller claims, before they bid.",
              "It also closes in the fall of junior year. McKinsey and Oliver Wyman took their US intern applications the March before. If you found consulting late, this is your second chance."],
        sections=[
            ("Start with the work: does the growth plan hold?", p(
                "The product is called commercial due diligence. A fund is about to buy a company. L.E.K. studies the market, calls customers, and tells the fund whether to believe the plan. One example on its site ends with the client bidding less.")
             + problem(
                 "Mini case: test the plan",
                 "Illustrative numbers. A pet dental company has $60M of sales in a $400M market that grows 6% a year. Management says sales will double to $120M in five years. (1) What share does that need? (2) Your research supports a rise from 15% to 18%, no more. With a 20% margin, a 10x exit and a fund that wants 2.5 times its money with no debt, how much lower should the bid be?",
                 [("Market in five years", "$400M x 1.06^5", m1(LK_MKT)),
                  ("Share now", "$60M / $400M", "15.0%"),
                  ("Share the plan needs", f"$120M / {m1(LK_MKT)}", f"{LK_SH:.1%}"),
                  ("Sales at 18% share", f"18% x {m1(LK_MKT)}", m1(LK_DIL)),
                  ("Exit value, plan", "$120M x 20% x 10", m1(LK_V1)),
                  ("Exit value, your case", f"{m1(LK_DIL)} x 20% x 10", m1(LK_V2)),
                  ("Highest bid, plan and yours", "exit value / 2.5", f"{m1(LK_P1)} and {m1(LK_P2)}")],
                 f"<b>Answer:</b> doubling sales means taking 7 points of share, not just riding the market. If only 3 points are real, the bid drops by about ${LK_P1 - LK_P2:.0f}M. That one slide is what the client paid for.")),
            ("The US calendar, role by role", tbl(
                ["Role", "Usual window", "Last cycle closed", "Read when?"], [
                    ["Summer Associate (juniors)", "August to September", "September 15, 2026, for summer 2027", "After the deadline"],
                    ["Associate, full-time (seniors)", "June to August", "August 31, 2026, for 2027", "As they arrive, so early helps"],
                    ["Lateral Associate (some experience)", "March and October", "Not dated", "As they arrive"],
                    ["Summer DDA Associate (data team)", "Fall", "November 5, 2026, for summer 2027", "Not stated"]])
             + p("A separate London summer 2027 role had a January 3, 2027 deadline. It is a UK job, and you get only one application a year, so it counts as yours.")),
            ("Which row is yours", ul(
                f"<b>Junior, 20.</b> Summer 2027 is gone. Your next L.E.K. date is June 2027, when full-time Associate jobs open for the class of 2028. Use this summer for anything with real analysis: {a('accounting-internship', 'accounting')}, {a('corporate-finance-internship', 'corporate finance')} or {a('search-fund-internship', 'a search fund')}. Then apply in the first two weeks, because that role is read on a rolling basis.",
                "<b>Senior, 21.</b> Full-time closed in August. The lateral window in March is for people with some experience, so it is a plan for a year from now, not for May. Take a job with numbers in it, then try again.",
                "<b>Sophomore, 19.</b> You have the best seat. Summer 2028 should open around August 2027. L.E.K. suggests starting case prep at least four months ahead, which puts your start in April.",
                "<b>Sophomores and juniors who identify as Black, Hispanic, Latinx or Indigenous.</b> Kaleidoscope is a virtual program that comes with a guaranteed first-round interview. It needs US citizenship or permanent residency. The page says 2027 details are coming soon.",
                "<b>Freshman, 18.</b> No program. Take statistics and economics, and join a club that does cases.",
                "<b>High school senior, 17.</b> Nothing to apply to. Read the mini case above and see if you enjoy it. That is a better test than any quiz.")),
            ("Five interviews, all on video", tbl(
                ["Stage", "What happens"], [
                    ["Online tests", "Two: one for reasoning, one for how you tend to work"],
                    ["First round", "Two case interviews, each with behavioral questions"],
                    ["Final round", "Two more cases, plus one business logic case"]])
             + p("Its site has three sample cases, including one about planes crossing between New York and Los Angeles. Work through that one with a pencil.",
                 f"Practice committing to an answer. L.E.K.'s own tips end with picking a course of action and staying open to new data. {a('brain-teasers-finance-interviews', 'Brain teasers')} and {a('consulting-case-interview', 'full cases')} both help.")),
            ("Five rules to know before you apply", ol(
                "<b>One office a year, worldwide.</b> Pick before you apply. You can't try Boston and then London.",
                "<b>Emailed resumes don't count.</b> Use the online form.",
                "<b>A transcript is required. A cover letter is not.</b>",
                "<b>No sponsorship</b> at the Associate level, and that includes students on CPT or STEM OPT.",
                "<b>Coffee chats aren't scored.</b> The firm says it does not count how many you had. Do one or two to learn, then go back to cases.")),
            ("Pay, length and offices", p(
                "The internship runs 8 to 10 weeks with a week of training, and interns do the same work streams as full-time Associates.",
                "We could not find pay printed for the generalist internship. The summer 2027 posting for the data team listed $1,850 a week, in Boston, Chicago, Los Angeles, New York and San Francisco. US offices overall are those five plus Atlanta and Houston.")),
            ("What else is coming up", openings(firm="parthenon|^bain$|^bcg|mckinsey|^stout|^lincoln", limit=8)),
            ("Sources", sources(
                (*LK_FAQ, "windows, rounds, tests, sponsorship, networking"), (*LK_APPLY, "one office per year"), (*LK_PREP, "sample cases and tips"),
                (*LK_PE, "400 projects a year"), (*LK_CDD, "what the work is"), (*LK_PROG, "length and duties"), (*LK_KAL, "eligibility and interview guarantee"),
                (*HARV, "September 15 and August 31 deadlines"), (*LK_DDA, "data team pay and cities"), (*LK_OFF, "US offices"),
                ("Road to Offer, LEK internship", "https://www.roadtooffer.com/blog/lek-internship", "London deadline"))),
        ],
        faqs=[
            ("When does the LEK internship for summer 2028 open?", "L.E.K. says US Summer Associate applications typically open in August and close in September. For summer 2028 that means about August 2027. The exact date is not posted."),
            ("What is the LEK internship acceptance rate?", "L.E.K. does not publish one. It says every application is reviewed."),
            ("How much do LEK interns make?", "The summer 2027 data team posting listed $1,850 a week. We did not find an official figure for the generalist role."),
            ("Does LEK require a cover letter?", "No. Its FAQ says a cover letter is not needed, but a transcript is."),
            ("Is LEK good for private equity?", "The work is close to it. L.E.K. reports more than 400 projects a year for private equity firms. You still need modeling practice, because diligence covers the market more than the debt."),
        ],
        related=["consulting-internship", "private-equity-internship", "oliver-wyman-internship", "kearney-internship", "bain-internship", "consulting-case-interview", "private-equity-interview-questions", "brain-teasers-finance-interviews"],
        cta=("Add the August window to your list and work back from it.", "See the calendar", "#recruit"),
    ),

    # ================================================================ Kearney
    dict(
        slug="kearney-internship", parent="consulting-internship",
        h1="Kearney Internship: Which Kearney, What It Pays and When It Closes",
        title="Kearney Internship: $8,300 a Month, Dates | M&A Prep",
        desc="The Kearney internship paid $8,300 a month for summer 2027 and closed in August 2026. Dates for 2028, the deals practice to rank, a solved case and a name trap.",
        short="The Kearney internship for summer 2027 paid $8,300 a month for 10 weeks and closed August 23, 2026. A second Chicago role closed December 1, 2026. Summer 2028 is not posted. Going by last year, be ready by mid-July 2027. It is for students one year from graduation.",
        lede=["Type Kearney internship into a search bar and two different firms come back. One is the global strategy firm. The other is a government accounting firm with almost the same name.",
              "Both hire interns. They want different majors, on different dates, for very different careers. Sort that out first."],
        sections=[
            ("Two firms, one name", tbl(
                ["", "Kearney", "Kearney &amp; Company"], [
                    ["What it is", "Management consulting", "A CPA firm that audits and advises government agencies"],
                    ["Website", "kearney.com", "kearneyco.com"],
                    ["Base", "Global", "Alexandria, Virginia"],
                    ["Intern major", "None named in the posting", "Accounting or information systems"],
                    ["Summer applications", "Closed in late August last cycle", "Usually close in late October"],
                    ["Extra program", "None we found for underclassmen", "A two-day externship in August, open to sophomores and up"],
                    ["Good for", "Strategy, private equity work, corporate roles", f"A CPA path. Compare {a('accounting-internship', 'accounting internships')}."]])
             + p("The rest of this page is about the first one.")),
            ("The summer 2027 cycle, start to finish", tbl(
                ["Date", "What happened"], [
                    ["July 21 or August 13, 2026", "Posting opened. Two trackers disagree on the day."],
                    ["August 23, 2026", "Deadline, 11:59 PM Central"],
                    ["September 9 to 15, 2026", "First round, virtual"],
                    ["September 25 or October 2, 2026", "Final round, virtual"],
                    ["December 1, 2026", "Deadline for the PERLab internship, a Chicago product team"],
                    ["January 2027", "PERLab interviews, both rounds virtual"]])
             + p("Notice how short it is. As little as 10 days to apply, and about 17 days from deadline to first interview. Your cases have to be good before the posting exists.")),
            ("What $8,300 a month means", tbl(
                ["Firm (summer 2027 posting)", "Listed pay", "About, per week"], [
                    ["Oliver Wyman, US internship", "$2,100 a week", "$2,100"],
                    ["Kearney, Summer Business Analyst", "$8,300 a month", f"${KE_WK:,.0f}"],
                    ["L.E.K., Summer DDA Associate", "$1,850 a week", "$1,850"]])
             + p("Kearney's job is exempt, so long weeks don't earn overtime. The full-time 2027 posting listed $100,000 to $105,000 in base pay, with a note that few people start at the top.",
                 "Offices for the internship were Chicago, New York, San Francisco and Toronto. Full-time covers nine cities.")),
            ("Rank the practices with a reason", p(
                "The application asks you to rank Kearney's practices. A finance student should look at <b>Private Equity and Principal Investors</b>, called PEPI. The posting describes work across the whole deal: strategy and screening, diligence, planning before and after closing, and selling off divisions.",
                "In the full-time posting, PEPI candidates had to choose Chicago or New York. Match your city to your practice, or the form contradicts itself.",
                f"Interested in the buying side? Read {a('private-equity-internship', 'private equity internships')} to see how the jobs differ.")),
            ("A cover letter paragraph to adapt", script_block(
                "Kearney asked for a cover letter, resume and transcript",
                "\"I ranked Private Equity and Principal Investors first because I like the question after the deal closes: what do we fix, in what order, and what is it worth? For my campus store I compared three suppliers, moved one order, and cut the unit cost by [your real number]. It was small, but it taught me that savings only count once someone changes how they buy.\"")
             + p("Fill the bracket with a true figure or cut the sentence. Interviewers will ask about it.")),
            ("Practice case: savings and what they are worth", problem(
                "Can buying better beat selling more?",
                "Illustrative numbers. A company has $500M of sales and $50M of EBITDA. You review three costs: $60M of packaging (8% savings possible), $50M of freight (6%), and $90M of IT and services (5%). Its owner values the company at 8 times EBITDA. What are the savings worth, and how much extra sales would match them?",
                [("Packaging", "$60M x 8%", "$4.8M"),
                 ("Freight", "$50M x 6%", "$3.0M"),
                 ("IT and services", "$90M x 5%", "$4.5M"),
                 ("Total yearly savings", "4.8 + 3.0 + 4.5", m1(KE_S)),
                 ("Added value at 8x", f"{m1(KE_S)} x 8", m1(KE_S * 8)),
                 ("Sales needed for the same profit", f"{m1(KE_S)} / 10% margin", f"${KE_S / .1:.0f}M, or {KE_S / .1 / 500:.1%} growth")],
                "<b>Say this:</b> \"The savings add about $98M of value. To get there by selling, sales would need to grow almost 25%. I would start with packaging, the biggest prize per dollar reviewed, and check whether contracts let us switch this year.\"")),
            ("Where you are, and the next move", qa([
                ("I'm 20 and a junior. Is it over?", f"For summer 2027, yes. Both roles are closed. Your next Kearney date is the full-time posting, which closed August 23 last cycle. Between now and then, get a summer role with numbers in it and practice {a('profitability-case-interview', 'profit cases')}."),
                ("I'm 21 and a senior.", f"The class of 2027 full-time deadline passed in August. Kearney is a poor use of your spring. Try {a('finance-jobs-without-internship', 'jobs that don&#39;t need an internship')} and firms that post in January."),
                ("I'm 19 and a sophomore.", "You are the target. The internship is for students one year from finishing, so the class of 2029 applies in summer 2027. Have a resume, cover letter and 20 practice cases done by July 15."),
                ("I'm 18 and a freshman.", "There is no first-year program that we could find. Get one job, any job, where you can measure something."),
                ("I'm 17 and still in high school.", "Nothing to apply for. If you like taking apart how a business spends money, supply chain and accounting classes lead here as well as finance does.")])),
            ("Consulting openings to compare", openings(cats=("Consulting",), text="intern|embark|explore", limit=6)),
            ("Sources", sources(
                (*KE_SBA, "role, length, offices"), (*KE_COPY, "deadline, interview dates, pay, practices, visa rule"), (*KE_PERL, "PERLab deadline and interviews"),
                (*KE_DL, "July opening date, full-time pay and cities, PEPI office rule"), ("Trackr, Kearney Summer Business Analyst Intern 2027", "https://app.the-trackr.com/programme/k9txnxs0vk/summer-business-analyst-intern-2027", "August opening date"), (*KE_CO, "externship and application season"), (*KE_CO2, "what Kearney &amp; Company does"),
                (*OW_US, "Oliver Wyman pay"), (*LK_DDA, "L.E.K. pay"))),
        ],
        faqs=[
            ("When will the Kearney summer 2028 internship open?", "No date is posted. The summer 2027 role opened in July or August 2026 and closed August 23, 2026. Be ready by mid-July 2027."),
            ("How much does a Kearney intern make?", "$8,300 a month before tax for summer 2027, which is about $1,915 a week. There is no overtime."),
            ("What is the Kearney acceptance rate?", "Kearney does not publish one."),
            ("Does Kearney sponsor visas for interns?", "The US posting says it can't consider candidates who need sponsorship now or later, and that includes STEM OPT extensions."),
            ("Is Kearney the same as Kearney & Company?", "No. Kearney is a strategy consulting firm. Kearney & Company is a CPA firm based in Virginia that works for government."),
        ],
        related=["consulting-internship", "lek-internship", "oliver-wyman-internship", "accenture-internship", "bcg-internship", "profitability-case-interview", "consulting-case-interview", "private-equity-internship"],
        cta=("Ten days is a short window. Get told when it opens.", "Track applications", "#recruit"),
    ),

    # ================================================================ Alvarez & Marsal
    dict(
        slug="alvarez-and-marsal-internship", parent="restructuring-internship",
        h1="Alvarez and Marsal Internship: Summer 2027 and 2028 Are Both Open",
        title="Alvarez and Marsal Internship 2027 and 2028 | M&A Prep",
        desc="The Alvarez and Marsal internship is hiring for two summers at once. Restructuring 2028, disputes and valuation 2027, pay, GPA rules and a 13-week cash flow.",
        short="The Alvarez and Marsal internship is hiring for two summers right now. Restructuring roles for summer 2028 are posted in seven US cities at $25 to $35 an hour. The Dallas disputes role for summer 2027, at $35 an hour, was still listed as open on January 2. The restructuring listing on one campus board ends January 23, 2027.",
        lede=["Many firms are done with summer 2027. An Alvarez and Marsal internship is one of the few serious finance seats a junior can still get, if you pick the right team.",
              "The catch: the famous team, restructuring, has moved on to summer 2028. What is left for 2027 is in disputes and valuation, so start there."],
        sections=[
            ("What is open, by summer", tbl(
                ["Team", "Summer", "Where", "Pay", "Status on January 2, 2027"], [
                    ["Restructuring and Turnaround", "<b>2028</b>", "New York, Atlanta, Scottsdale, Houston, Dallas, Los Angeles, Troy MI", "$25 to $35 an hour", "Open. Reposted December 17. Duke's copy is still up and ends January 23, 2027."],
                    ["Case Management Services (bankruptcy admin)", "<b>2028</b>", "Chicago", "$25 to $35 an hour", "Open. Posted December 17."],
                    ["Disputes and Investigations", "2027", "Dallas", "$35 an hour", "Listed as open by a tracker. Dated December 15 on the firm's own list."],
                    ["Disputes and Investigations", "2027", "Denver", "$35 an hour", "Gone from the firm's list."],
                    ["Valuation, alternative investments", "2027", "New York", "$35 an hour", "Unclear. Middlebury lists it until January 5, 2027, and a tracker shows it open, but it was not on A&amp;M's own list on December 22. Try it first."],
                    ["Disputes and Investigations", "2027", "Chicago", "Not shown", "Listed as open by a tracker since September 15. We could not confirm it."]])
             + p("A&amp;M's own job pages would not load for us on January 2, so the statuses come from Duke, Middlebury and the Inroad tracker.")
             + p("A&amp;M fills these as people apply. Its Denver posting said candidates are looked at until the job is gone, and it left the list within two weeks of that date. So open the firm's own intern list (first link in Sources) and apply the day you see a fit.")),
            ("Match your grade and GPA to a team", tbl(
                ["You", "Best fit", "The rule that decides it"], [
                    ["<b>Junior, 20</b>, class of 2028", "Disputes in Dallas for summer 2027. Try valuation too.", "Dallas asks for a 3.7. Denver asked for a 3.0 for the same job, so check every city that posts."],
                    ["<b>Senior, 21</b>, class of 2027", "Disputes in Dallas", "Dallas accepts a 2027 or 2028 graduation date, so a senior qualifies. You need the 3.7."],
                    ["<b>Sophomore, 19</b>, class of 2029", "Restructuring for summer 2028", "The posting names no GPA and no graduation year. It wants accounting, finance or another analytical major."],
                    ["<b>Freshman, 18</b>", "Nothing yet", "Take financial accounting early. Every seat above leans on it."],
                    ["<b>High school senior, 17</b>", "Nothing", "Read one bankruptcy story about a store you know. It is a free way to find out if this work interests you."]])
             + p(f"The disputes and valuation roles need US work rights without sponsorship. If that rules you out, start with {a('finance-internships-for-international-students', 'internships for international students')}.")),
            ("What a restructuring summer analyst does", ul(
                "Updates <b>13-week cash flow</b> models, the weekly forecast that shows when a company runs out of money",
                "Helps prepare and run bankruptcy cases",
                "Pulls research from court filings, SEC reports and Capital IQ",
                "In the Chicago admin team: creditor lists, claims checks and payment reviews for Chapter 11 cases")
             + p(f"The firm names Lehman Brothers, FTX and Red Lobster among its cases. It is not a bank. It works inside the company, while {a('houlihan-lokey-internship', 'Houlihan Lokey')} and others advise on the debt. See {a('what-is-restructuring-investment-banking', 'what restructuring banking is')}.")),
            ("Do the work: a 13-week cash flow", problem(
                "Which week does the company run out of room?",
                "Illustrative numbers, in millions. Opening cash is $8.0. Every week it collects $5.0 and pays suppliers $4.2. Payroll of $1.8 goes out every even week. Rent and interest of $0.9 are due in weeks 1, 5, 9 and 13. A $3.5 insurance bill hits in week 6. The lender requires at least $2.0 in the bank. When does it break the rule? The CEO wants to spread the insurance over weeks 6 to 10. Does that fix it?",
                [("Week 5 cash", "after 2 payrolls and 2 rent dates", m1(AM_A[4])),
                 ("Week 6 cash", "6.6 + 5.0 - 4.2 - 1.8 - 3.5", m1(AM_A[5])),
                 ("Week 7 cash", "2.1 + 0.8", m1(AM_A[6])),
                 ("Week 8 cash", "2.9 + 0.8 - 1.8", f"{m1(AM_A[7])}, below $2.0M"),
                 ("With insurance spread, week 9", "3.5 replaced by 0.7 a week", m1(AM_B[8])),
                 ("With insurance spread, week 10", "all five payments made", f"{m1(AM_B[9])}, below $2.0M"),
                 ("Week 13 cash, either way", "same bills, same total", m1(AM_A[12]))],
                "<b>Answer:</b> the rule breaks in week 8. Spreading the bill buys two weeks and changes nothing after that. Look at any normal four weeks: $20.0M comes in and $21.3M goes out. That is a business problem, not a timing problem. Saying so is the whole interview.")),
            ("How each team interviews", ul(
                "<b>Transaction Advisory (deals).</b> Apply to your top city. Then a virtual interview, then a final in person. The summer 2027 due diligence internship wanted an accounting degree, a CPA track and graduation by May 2028, so most finance majors can't take it.",
                "<b>Private Equity Performance Improvement.</b> Two rounds, on campus or online, for undergraduates and MBAs.",
                f"<b>Restructuring.</b> No published format. Expect accounting, cash and \"why restructuring\" questions. Prepare with {a('restructuring-interview-questions', 'restructuring interview questions')} and {a('why-restructuring-answer', 'a why restructuring answer')}.")),
            ("An email worth sending this week", p(
                "When we read it on December 22, the Chicago 2028 posting asked for a spring 2026 graduation date. That is almost certainly left over from an old version. Asking about it is a useful reason to write.")
             + mail("Question on the 2028 Restructuring Summer Analyst role",
                    "Hello, I'm a sophomore at [school] studying [major], graduating in May 2029.\nThe Case Management Services posting for summer 2028 lists a spring 2026 graduation. Could you confirm which class year you are hiring?\nI have already built a small 13-week cash flow model for practice and would be glad to send it with my application.\nThank you, [name]")
             + p("Only claim the model if you built one. The problem above is a fair start. " + MINOR)),
            ("Restructuring openings right now", openings(firm="alvarez|piper|pjt|houlihan|evercore|lazard", text="restructur|alvarez", limit=8)),
            ("Sources", sources(
                (*AM_LIST, "open cities and post dates"), (*AM_NACR, "duties, pay, majors"), (*AM_DUKE, "summer 2028 dates"), (*AM_CMS, "Chicago role and the 2026 date"),
                (*AM_DAL, "3.7 GPA, 2027 or 2028 graduation"), (*AM_DEN, "3.0 GPA, ongoing review"), (*AM_VAL, "dates and pay, class of 2028"), (*AM_TRK, "Dallas, Chicago and New York roles still shown January 2, 2027"),
                (*AM_TAG, "deal team steps and CPA rule"), (*AM_UGA, "CPA track for summer 2027"), (*AM_PEPI, "two interview rounds"))),
        ],
        faqs=[
            ("Is the Alvarez and Marsal summer 2028 internship open?", "Yes, for restructuring. The summer analyst role is posted in seven US cities, plus a case management role in Chicago. Duke's listing ends January 23, 2027."),
            ("How much does Alvarez and Marsal pay interns?", "The summer 2028 restructuring posting lists $25 to $35 an hour. The summer 2027 disputes and valuation postings list $35."),
            ("What GPA does Alvarez and Marsal want?", "It depends on the team. Dallas disputes asks for a 3.7, Denver disputes asked for a 3.0, and the restructuring posting prints no number."),
            ("What is the acceptance rate?", "The firm does not publish one."),
            ("Can seniors apply?", "The Dallas disputes internship accepts a 2027 graduation date, so yes there. For the rest, look at entry-level jobs instead."),
        ],
        related=["restructuring-internship", "restructuring-interview-questions", "why-restructuring-answer", "houlihan-lokey-internship", "what-is-restructuring-investment-banking", "junior-year-finance-internships", "bdo-internship", "accounting-interview-questions"],
        cta=("Restructuring interviews test accounting under pressure. Practice it.", "Start training", "#interview"),
    ),

    # ================================================================ Grant Thornton
    dict(
        slug="grant-thornton-internship", parent="accounting-internship",
        h1="Grant Thornton Internship: Which Team Fits Your Major, Pay and Dates",
        title="Grant Thornton Internship: Pay, GPA, Dates | M&A Prep",
        desc="A Grant Thornton internship pays about $37 to $42.50 an hour. Valuation wants finance majors, due diligence wants accounting. Dates, GPA and interviews.",
        short="A Grant Thornton internship pays about $37 to $42.50 an hour in the summer 2027 advisory postings we read, usually with a 3.0 GPA minimum. Your major picks the team: valuation asked for a finance degree, due diligence asked for accounting. On January 2, 2027 the firm's own site showed no summer 2028 internship yet.",
        lede=["It is easy for a finance major to skip the Grant Thornton internship and file it under accounting. One posting says otherwise. The valuation and modeling team in Chicago required a finance degree and listed accounting only as a preferred minor.",
              "The team next to it, due diligence, required the opposite. Apply to the wrong one and you are out before anyone reads your resume."],
        sections=[
            ("Finance or accounting? The posting decides", tbl(
                ["Summer 2027 role", "Major it asked for", "GPA", "Pay", "Status"], [
                    ["Valuation and Modeling, Chicago", "<b>Finance required.</b> Accounting minor preferred.", "3.0 minimum", "$37 an hour", "Posted August 27, 2026. Gone from the firm's site."],
                    ["Valuation and Modeling, Houston", "<b>Finance required.</b> Accounting minor preferred.", "3.0 minimum", "Not shown", "Posted December 29, 2026, and set to come down at the end of January 2."],
                    ["Financial Due Diligence, New York", "<b>Accounting required</b>", "3.0 minimum", "$40 an hour", "Closed September 25, 2026"],
                    ["Transfer Pricing, New York", "Business, economics, accounting or finance", "3.0 preferred", "$40 an hour", "Posted November 12, 2026. Gone from the firm's site on January 2."],
                    ["Risk Advisory, San Francisco", "Accounting, finance or IT", "3.0", "$42.50 an hour", "Gone from the firm's site on January 2."]])
             + p("Look at the Houston row. A valuation seat for finance majors went up four days after Christmas with a five-day window. New summer 2027 seats can still appear, and they can be that short. Search \"Summer 2027\" on " + x(GT_JOBS, "the firm's job site") + " every Monday and Thursday.",
                 "Transfer pricing is the one most people miss. It sets the prices that parts of one company charge each other across borders, and the posting mentions helping with valuation reports. Economics students should look hard at it next time.",
                 "Houston came from the firm's own site. The other four came from job board copies. None offer visa sponsorship. Old Grant Thornton listings stay on job boards long after they close, so trust the firm's site.")),
            ("Three seasons, not just summer", tbl(
                ["Season", "Runs", "Who should care"], [
                    ["Winter", "January to March or April", "Accounting majors who can take a lighter spring"],
                    ["Summer", "June to July or August", "Everyone"],
                    ["Fall", "September to November or December", "A junior with no summer offer who can move classes around"]])
             + p(f"Fall is the season people forget. If your summer falls through, a fall internship before a spring graduation keeps you in the game. See {a('off-cycle-finance-internships', 'off-cycle internships')} and {a('no-internship-junior-year-finance', 'what to do with no junior internship')}.")),
            ("Turn reported profit into real profit", problem(
                "A quality of earnings question",
                "Illustrative numbers. A seller reports EBITDA of $6.0M and wants 8 times that. You find: the owner pays himself $0.3M but a hired CEO costs $0.5M. A one-time lawsuit cost $0.4M. A customer worth $0.7M of profit left in November. December includes January work with $0.25M of profit. Repairs of $0.15M were booked as an asset. What is the business worth at 8x?",
                [("Reported EBITDA", "", "$6.00M"),
                 ("Market pay for a CEO", "0.3 - 0.5", "-$0.20M"),
                 ("One-time lawsuit", "add back", "+$0.40M"),
                 ("Lost customer", "won't be there next year", "-$0.70M"),
                 ("Sales booked early", "belongs to next year", "-$0.25M"),
                 ("Repairs hidden on the balance sheet", "should be an expense", "-$0.15M"),
                 ("Adjusted EBITDA", "sum", m2(GT_ADJ)),
                 ("Value at 8x", f"{GT_ADJ:.1f} x 8, against 6.0 x 8", f"{m1(GT_ADJ * 8)}, against $48.0M")],
                f"<b>Answer:</b> {m1(GT_ADJ * 8)}. Five small findings took $7.2M off the price. Only one of them helped the seller. That is why buyers pay for this work.")
             + p(f"More on this in {a('quality-of-earnings-report', 'how a quality of earnings report works')} and {a('valuation-multiples', 'valuation multiples')}.")),
            ("Your year, in one card each", card("Junior, 20 (class of 2028)", [
                "No summer 2027 internship is safely open today, so set a reminder to search twice a week through March.",
                "While you are there, search for fall 2027. Apply where your major is named, not where it is tolerated.",
                f"This is a real route into deals: both the valuation and due diligence teams work on transactions. Learn {a('valuation-methods-explained', 'the main valuation methods')} before the call."])
             + card("Senior, 21 (class of 2027)", [
                 "Internships are open to graduate students as well, so a master's in accounting or finance puts you back in the pool.",
                 "Without one, apply to associate roles. Lead with the closest thing you have done to checking someone else's numbers."])
             + card("Sophomore, 19 (class of 2029)", [
                 "Empower is a one-day virtual program for freshmen and sophomores who plan an accounting degree. An interest form for 2027 is on the students page.",
                 "Summer 2027 postings opened in late August 2026. Expect summer 2028 to start in the second half of 2027."])
             + card("Freshman, 18", [
                 "Empower is yours too, for two years running. If you are choosing between finance and accounting, the table at the top is a good reason to take both intro classes."])
             + card("High school senior, 17", [
                 "Nothing to apply to yet. Empower asks for college students, and you will qualify next fall."])),
            ("What interviews are like", p(
                "Grant Thornton does not publish its interview steps or an acceptance rate. One site gathered 130 reports from US and Canadian candidates between 2010 and 2026:")
             + tbl(["What they reported", "Number"], [
                 ["Usual format", "Back-to-back chats, about 30 minutes each"],
                 ["Rated it hard", "2%"],
                 ["Middle time to a decision", "21 days"],
                 ["Busiest months", "February, March and October"],
                 ["Said they got an offer", "78%"]])
             + p("Don't read 78% as your odds. People with offers write reviews. People without them mostly don't.")),
            ("An answer for \"why Grant Thornton?\"", p(
                "Here is a fact worth using. Since May 2024 the advisory and tax business has been controlled by a private equity firm, New Mountain Capital. The audit practice stays separately owned.")
             + script_block("Say this, in your words",
                            "\"I want to work on deals, and I noticed the firm went through one. New Mountain Capital bought control of the advisory and tax side in 2024. So the people here have been on both sides of due diligence. I'd like to learn valuation somewhere that has just been valued.\"")),
            ("Related openings we track", openings(text="valuation|audit|accounting|\\btax\\b|transfer pricing|due diligence", limit=8)),
            ("Sources", sources(
                (*GT_VAL, "finance degree rule, pay, GPA"), (*GT_HOU, "Houston dates, major, GPA"), (*GT_JOBS, "what was listed on January 2, 2027"), (*GT_FDD, "accounting rule, pay, deadline"), (*GT_TP, "date, majors, pay"), (*GT_RISK, "pay and majors"),
                (*GT_STU, "seasons and Empower"), (*GT_SIM, "no published GPA, format or acceptance rate"), (*GT_REP, "interview reports"),
                (*GT_NMC, "control and date"), (*GT_PR, "how the firm was split"), (*GT_28, "opening date and no 2028 postings on November 25, 2026"))),
        ],
        faqs=[
            ("When do Grant Thornton internships for summer 2028 open?", "None were on the firm's site on January 2, 2027. Summer 2027 roles began appearing in late August 2026, so late August 2027 is a fair guess."),
            ("How much do Grant Thornton interns make?", "The summer 2027 advisory postings we read listed $37 to $42.50 an hour, depending on city and team."),
            ("Can finance majors intern at Grant Thornton?", "Yes. The Chicago and Houston valuation roles required a finance degree, and transfer pricing and risk advisory also accepted finance."),
            ("What GPA do you need?", "The postings we read used 3.0, sometimes as a minimum and sometimes as a preference."),
            ("What is the acceptance rate?", "The firm does not publish it. The 78% offer figure online comes from people who chose to report."),
        ],
        related=["accounting-internship", "bdo-internship", "rsm-internship", "quality-of-earnings-report", "valuation-methods-explained", "deloitte-internship", "off-cycle-finance-internships", "accounting-interview-questions"],
        cta=("Practice accounting and valuation questions in short rounds.", "Start training", "#train"),
    ),

    # ================================================================ RSM
    dict(
        slug="rsm-internship", parent="accounting-internship",
        h1="RSM Internship: The 90-Credit Rule, Elevate, Pay and Dates",
        title="RSM Internship: 90-Credit Rule, Pay, Dates | M&A Prep",
        desc="An RSM internship depends on credits, not class year: 90 hours by the start date. Pay of $30 to $41 an hour, Elevate and Explore dates, and deal seats.",
        short="An RSM internship pays about $30 to $41 an hour in the postings below, and most need 90 college credits by the start date. RSM hires very early. Its first batch of summer 2028 roles was tied to a January 2027 conference called Elevate and closed October 4, 2026. More summer 2028 roles are expected.",
        lede=["The RSM internship postings we read don't ask what year you are in. They ask how many credits you will have. The usual number is 90.",
              "That one line explains the timetable. It is why sophomores applied last fall for summer 2028, and why a junior can still find a tax seat."],
        sections=[
            ("Count your credits first", p(
                "A full load is about 15 credits a semester. This table is simple arithmetic, not RSM's words. Add any AP or summer credits you have.")
             + tbl(["You are", "Credits after fall term", "When you reach 90", "Internship that fits"], [
                 ["19, sophomore, class of 2029", "about 45", "May or June 2028", "<b>Summer 2028.</b> This is your cycle, right now."],
                 ["20, junior, class of 2028", "about 75", "May 2027", "<b>Summer 2027</b> or <b>winter 2028</b>"],
                 ["21, senior, class of 2027", "about 105", "Already there", "Full-time roles, or a master's year with an internship in it"],
                 ["18, freshman, class of 2030", "about 15", "May 2029", "Too early to intern. Explore is built for you."],
                 ["17, high school senior", "0, plus any AP credit", "2030", "Nothing yet. AP credit can move that date up."]])),
            ("RSM's calendar, honestly labeled", tbl(
                ["What", "For", "Status on January 2, 2027"], [
                    ["Elevate 2027 plus summer 2028 internship", "Students who hit 90 credits by summer 2028", "Main group closed October 4, 2026. A tracker still shows two tax versions, Dallas and Houston."],
                    ["Elevate conference", "People already picked", "January 5 to 8, 2027. Unpaid, but travel is covered."],
                    ["Federal Tax, Madison, Wisconsin, <b>summer 2027</b>", "Accounting majors with 90 credits", x(RS_MAD, "Open on RSM's own site") + ", $30 to $35 an hour. No deadline shown."],
                    ["International Business Tax, Houston, <b>summer 2027</b>", "Juniors", "Listed at the University of Houston until February 11, 2027"],
                    ["State and Local Tax, Houston, <b>winter 2028</b>", "Accounting majors with 90 credits", "Listed at the University of Houston until January 27, 2027. WayUp has closed its copy, so check RSM's site."],
                    ["Explore, spring 2027", "Two or more years from graduating", "Interest page is open. No date yet."]])
             + p(f"Winter 2028 means January to about April of 2028, in tax season. It costs you a lighter spring term. It also counts as real experience before you graduate. See {a('finance-internship-deadlines', 'the full deadline calendar')}.")),
            ("The deal seats, and who gets them", card("Accounting majors", [
                "<b>Deal Services, Financial Due Diligence</b>, Chicago, summer 2027: $33 to $39 an hour, accounting major, 90 credits, 3.0 GPA preferred. It went up around the end of August and was gone by September 2, 2026.",
                "<b>Transaction Advisory Consulting</b>, Boston, summer 2027: $34 to $40 an hour, 3.5 GPA preferred, 20% to 30% travel. It was gone by March 16, 2026, more than a year ahead.",
                "Summer 2028 versions have not been posted. Watch this month."])
             + card("Finance majors", [
                 "Your seat is <b>Strategy and Management Consulting</b>. The summer 2027 role in New York named finance as a major, listed M&amp;A among its specialties and paid $35 to $41 an hour, with a 3.5 GPA preferred. It opened September 4 and closed September 28, 2026.",
                 "If that repeats, the summer 2028 version opens around September 2027. The two deal roles above name accounting, so don't fight that.",
                 "A double major in accounting and finance is described as an ideal match for the deals team. If you are a sophomore with room, that is the cheapest fix there is.",
                 f"Otherwise compare {a('grant-thornton-internship', 'Grant Thornton')}, where a valuation role asked for finance."])),
            ("What the interview is, by the numbers", p(
                "RSM doesn't publish its stages or an acceptance rate. In 110 reports collected from US and Canadian candidates, most described friendly talks about their resume and why they chose that service. The middle wait was 21 days. Just 1% called it hard. In those reports, March, October and November were the busy months.",
                "RSM does publish prep tips. It says \"tell me about yourself\" is usually the first question, and it wants three things: your background, what sets you apart, and why this job.")
             + script_block("Sample answer for a finance and accounting student",
                            "\"I'm a junior studying accounting and finance. Last year I took over the books for my club and found we had counted one sponsor twice. Fixing it was boring and I loved it. I want deal services because it is the same job with higher stakes: find what is wrong before the money moves. And I'd rather learn that on mid-size companies, where one mistake actually matters.\"")
             + p(f"Forty seconds is enough. Then expect Excel and basic accounting. Review {a('accounting-interview-questions', 'accounting interview questions')} and {a('behavioral-interview-questions-finance', 'behavioral questions')}.")),
            ("A deal question to practice", problem(
                "Who pays for the missing working capital?",
                "Illustrative numbers, in millions. A company is sold for $30.0 on a cash-free, debt-free basis. It has $6.0 of debt and $1.5 of cash. Working capital at the end of the last four quarters was $4.0, $5.2, $6.8 and $4.8. The deal sets the target at the four-quarter average. On closing day it is $4.1, because the owner chased customers early and paid suppliers late. What does the seller walk away with?",
                [("Target (the peg)", "(4.0 + 5.2 + 6.8 + 4.8) / 4", m1(RS_PEG)),
                 ("Shortfall", f"{RS_PEG:.1f} - 4.1", m1(RS_PEG - 4.1)),
                 ("Price less debt plus cash", "30.0 - 6.0 + 1.5", "$25.5M"),
                 ("Less the shortfall", f"25.5 - {RS_PEG - 4.1:.1f}", m1(RS_EQ))],
                f"<b>Answer:</b> {m1(RS_EQ)}. The owner's trick moved cash forward but the peg took it back. Follow-up you may get: what if the target were last quarter's $4.8? The shortfall drops to $0.7M, so the seller gains $0.4M. That is why both sides argue about the average.")),
            ("What to do this week", ul(
                "<b>Junior:</b> apply to the Madison or Houston tax role if it fits, then set an alert for winter 2028. Accounting majors should apply to more than one office.",
                "<b>Senior:</b> search \"associate\" on RSM's careers site, not \"intern\". If you are short of the 150 credits a CPA needs, ask about a master's year and an internship inside it.",
                "<b>Sophomore:</b> check RSM's site every Monday this month. One tracker expects the main summer 2028 group in early January, though that is an estimate. We saw none on RSM's site on January 2.",
                "<b>Freshman:</b> fill in the Explore interest page. It is one virtual day for accounting, business or IT majors, and RSM says it doesn't guarantee an interview.")),
            ("More accounting and deal openings", openings(firm="^(rsm|kpmg|pwc|ey|deloitte|bdo|grant)\\b", limit=8)),
            ("Sources", sources(
                (*RS_ELEV, "conference dates, pay, 90 credits"), (*RS_ELG, "October 4 deadline, unpaid conference"), (*RS_28, "summer 2028 roles open and closed"),
                (*RS_MAD, "Madison pay and rules"), (*RS_BAU, "Houston listing dates"), (*RS_TAX, "winter 2028 rules"), (*RS_FDD, "Chicago pay, rules, removal date"), (*RS_STR, "New York pay, majors, close date"), (*RS_TRK, "September 4 open date"), (*RS_TAC, "Boston pay, GPA, travel"),
                (*RS_EXP, "who Explore is for"), (*RS_EXP2, "spring 2027 interest"), (*RS_CON, "ideal majors by team"), (*RS_INT, "interview tips"), (*RS_REP, "interview reports"),
                ("Trackr, US summer 2028 timeline", "https://the-trackr.com/blog/us-finance-summer-2028-timeline/", "early January estimate"))),
        ],
        faqs=[
            ("When do RSM internships for summer 2028 open?", "Some already did. The Elevate plus summer 2028 roles closed October 4, 2026. A tracker still showed two tax versions, and it is estimated that the main group posts in early January 2027."),
            ("How much do RSM interns get paid?", "The postings we read list $30 to $41 an hour, depending on the city and team."),
            ("What GPA does RSM want?", "Most postings prefer a 3.0. Elevate preferred a 3.4, and the Boston deals role preferred a 3.5."),
            ("What is RSM Elevate?", "A conference in January for students who have been picked for a later internship. One application covers both. The conference is unpaid, and RSM pays for travel."),
            ("Does RSM sponsor visas for interns?", "The postings we read say no."),
        ],
        related=["accounting-internship", "grant-thornton-internship", "bdo-internship", "kpmg-internship", "sophomore-finance-internships", "accounting-interview-questions", "quality-of-earnings-report", "finance-internship-deadlines"],
        cta=("Get new accounting and deal internships as they post.", "Track openings", "#recruit"),
    ),

    # ================================================================ BDO
    dict(
        slug="bdo-internship", parent="accounting-internship",
        h1="BDO Internship: The Investment Bank Inside an Accounting Firm",
        title="BDO Internship: Banking Seat, Pay, Dates | M&A Prep",
        desc="A BDO internship can be an investment banking one. Summer 2027 and 2028 seats, pay from $28 to $45 an hour, who qualifies, interviews and a valuation solved.",
        short="A BDO internship can mean audit, tax or real investment banking. BDO owns a bank, BDO Capital Advisors, whose summer 2028 analyst role in Richmond is open at $28 to $32 an hour. Pay across BDO runs from $28 to $45 an hour depending on the state.",
        lede=["The most useful BDO internship for a finance major is not in accounting. The firm owns an investment bank that sells companies worth $25 million to $500 million, and it hires summer analysts.",
              "It is easy to miss. The job sits on an accounting firm's website, among the audit and tax listings."],
        sections=[
            ("The banking seat", card("BDO Capital Advisors, Investment Banking Summer Analyst", [
                "<b>The work:</b> comparable companies, past deals, DCF models and pitch books, mostly for owners selling their company.",
                "<b>Major:</b> finance or accounting preferred.",
                "<b>Class year:</b> finished junior year preferred. For summer 2028 that is the class of 2029.",
                "<b>GPA:</b> none printed.",
                "<b>Summer 2028:</b> " + x(BD_28O, "Richmond") + ". Up since September 25, 2026 and still open on January 2, 2027. No deadline shown.",
                "<b>Summer 2027:</b> " + x(BD_27R, "Richmond") + " and " + x(BD_27S, "San Francisco") + ". Both were still open on BDO's own site on January 2, 2027.",
                "<b>Full-time, class of 2027:</b> " + x(BD_FT, "analyst in San Francisco") + ", $90,000 to $100,000 a year, starting summer 2027. Also open January 2."], tag="Finance majors start here")
             + p(f"Small deals mean small teams, and small teams give interns real work. Compare {a('investment-banking-internship', 'the wider banking internship market')} and {a('baird-internship', 'Baird')}, another middle-market name.")),
            ("The pay looks low. Here is why.", tbl(
                ["Posting", "Where", "Hourly pay"], [
                    ["Investment banking, summer 2028", "Richmond, Virginia", "$28 to $32"],
                    ["Investment banking, summer 2027", "California", "$40 to $45"],
                    ["Core tax, summer 2028", "Chicago, Illinois", "$36 to $40"],
                    ["Turnaround and restructuring, summer 2027 (closed)", "New York City", "$36 to $40"]])
             + p("A Chicago tax intern was listed above a Richmond banking intern. That is about the state, not the job. The same banking posting shows $36 to $40 for Illinois.",
                 "At 40 hours, $28 to $32 is about $1,120 to $1,280 a week before tax. One tracker puts the middle of posted banking intern pay at $46 to $55. What you are buying here is the title and a real sale to talk about in your next interview.")),
            ("How the year you are in changes the plan", tbl(
                ["Age and class", "First move", "Backup"], [
                    ["<b>20</b>, junior, 2028", "Apply to the summer 2027 banking seats in Richmond and San Francisco now. They are late listings and may vanish.", f"{x(BD_RISK, 'Risk advisory in Chicago')} for summer 2027. It takes finance majors, lists $36 to $40 an hour in Illinois, and its posting ends January 31, 2027. Also see {a('junior-year-finance-internships', 'junior year options')}."],
                    ["<b>21</b>, senior, 2027", "Apply to the full-time banking analyst job in San Francisco. A degree is required, and an internship in finance is preferred. You must pass the Series 79 and 63 exams soon after you start.", f"{a('finance-jobs-without-internship', 'Finance jobs that skip the internship')}, or a master's program, which the posting accepts."],
                    ["<b>19</b>, sophomore, 2029", "The Richmond summer 2028 seat. Apply in the next two weeks.", "BDO's site showed five other summer 2028 seats on January 2, all audit or tax, in Philadelphia, New Jersey and Dallas."],
                    ["<b>18</b>, freshman, 2030", "Pathway to Success, for students three or more years from graduating. Next online session: April 22, 2027.", "Sign up for its mentor program, April 22 to May 7, 2027."],
                    ["<b>17</b>, high school senior", "Nothing now. Pathway to Success will fit you next year.", "Take the accounting elective if your school has one."]])),
            ("Value a company the way this team would", problem(
                "What range do you show the owner?",
                "Illustrative numbers. A family company earns $9.0M of EBITDA and has $12M of net debt. Similar public companies trade at 7.0x to 9.0x. Past deals closed at 7.5x to 8.5x. Free cash flow is $6.0M next year, grows 5% a year through year 5, then 3% forever. Use discount rates of 12% to 14%. Where do all three methods agree, and what does the family keep?",
                [("Comparable companies", "$9.0M x 7.0 to 9.0", "$63.0M to $81.0M"),
                 ("Past deals", "$9.0M x 7.5 to 8.5", "$67.5M to $76.5M"),
                 ("DCF at 14% and 12%", "five years plus terminal value", f"{m1(BD_LO)} to {m1(BD_HI)}"),
                 ("Where all three overlap", "highest low to lowest high", f"$67.5M to {m1(BD_HI)}"),
                 ("Less net debt", "minus $12M", f"$55.5M to {m1(BD_HI - 12)} for the family")],
                "<b>What to say:</b> \"All three support about $68M to $71M. I would open above that, near what past buyers paid at the top, and explain which buyer would stretch and why.\" Owners care about the last line, so always finish with what they keep.")
             + p(f"New to this? Read {a('valuation-methods-explained', 'valuation methods')} and {a('how-to-value-a-small-business', 'how small businesses are valued')} first.")),
            ("Interviews at BDO", ul(
                "BDO asks you to choose a business line before you interview. Don't write \"open to anything\". Pick one and say why.",
                "It says everyone who interviews hears back, and that all jobs are posted for every student, even if BDO never visits your campus.",
                "In 87 reports from US and Canadian candidates, most describe one or more relaxed talks of about half an hour. The middle time to a decision was 14 days.",
                "Few reports mention technical questions, and they cover the accounting side. For the bank, prepare for technicals anyway.")
             + qa([
                 ("Why BDO and not a Big Four firm?", "Pick one true reason. For example: \"I want deals where the owner is in the room. BDO's bank works on companies worth $25 million to $500 million, so the seller is often the founder.\""),
                 ("Audit, tax or advisory?", "Name one, link it to a class or job, and add what you would miss about the others. A choice with a reason beats a safe answer."),
                 ("Walk me through a DCF.", f"Forecast free cash flow, pick a discount rate, add a terminal value, bring it all back to the present, then subtract net debt. Practice out loud with {a('dcf-interview-questions', 'DCF questions')}.")])),
            ("How big is the rest of it?", p(
                "One site counted 72 BDO internship listings on November 2, 2026: 23 for summer 2027, 19 for summer 2028, 22 for winter 2028, 6 for winter 2027, and the rest rolling or undated. More than half were in assurance. Most never name a class year, so read the start date instead.",
                f"BDO also ran a turnaround and restructuring internship in New York for summer 2027. It took finance majors and was gone by September 1, 2026. If that is your interest, {a('alvarez-and-marsal-internship', 'Alvarez and Marsal')} is still hiring.")),
            ("BDO openings in our tracker", openings(firm="^BDO|^stout|^lincoln|^baird", limit=8)),
            ("Sources", sources(
                (*BD_28O, "summer 2028 role, post date"), (*BD_28, "deal size, state pay ranges"), (*BD_WAD, "confirms the 2028 role on BDO's site, typical banking intern pay"), (*BD_27R, "summer 2027 Richmond"), (*BD_27S, "summer 2027 San Francisco"), (*BD_FT, "full-time pay and rules"), (*BD_RISK, "Chicago pay, majors, end date"), (*BD_JOBS, "summer 2028 seats listed January 2, 2027"),
                (*BD_TAX, "Chicago tax pay"), (*BD_TRS, "restructuring role and pay"), (*BD_CNT, "count by season and practice"),
                (*BD_FAQ, "application and interview rules"), (*BD_PATH, "session and mentor dates"), (*BD_REP, "interview reports"))),
        ],
        faqs=[
            ("Does BDO have an investment banking internship?", "Yes. BDO Capital Advisors hires investment banking summer analysts. On January 2, 2027 it listed summer 2028 in Richmond and summer 2027 in Richmond and San Francisco."),
            ("How much do BDO interns make?", "The postings we read run from $28 an hour in Virginia to $45 in California. State matters more than team."),
            ("When do BDO internships for summer 2028 open?", "Many are open already. BDO's site listed six on January 2, 2027: the Richmond banking role and five in audit or tax. A count on November 2, 2026 found 19, so seats do close."),
            ("What is the BDO acceptance rate?", "BDO does not publish one. A 77% offer rate you may see comes from people who chose to write a review, so it runs high."),
            ("Do you need to be an accounting major?", "For audit and tax, yes in the postings we read. For banking, restructuring and some risk roles, finance is fine."),
        ],
        related=["accounting-internship", "investment-banking-internship", "grant-thornton-internship", "rsm-internship", "baird-internship", "william-blair-internship", "valuation-methods-explained", "dcf-interview-questions"],
        cta=("Heading for the banking seat? Practice the technicals first.", "Start training", "#interview"),
    ),
]
