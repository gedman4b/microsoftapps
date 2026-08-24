"""Realistic in-memory M365 fixture data for Nova Retail Group (fictional company).

Used by MockGraphClient so the whole app is demoable with zero Azure setup.
"""

from app.models import (
    CalendarEvent,
    DocumentContent,
    EmailContent,
    SiteSummary,
    TeamsMessage,
    UserProfile,
)

USER_PROFILE = UserProfile(
    display_name="Jordan Blake",
    job_title="Senior Program Manager, Operations",
    department="Operations",
    email="jordan.blake@novaretailgroup.com",
)

SITES: list[SiteSummary] = [
    SiteSummary(
        id="site-finance",
        name="Finance",
        description="Budgets, forecasts, vendor contracts, and quarterly close documents.",
        web_url="https://novaretailgroup.sharepoint.com/sites/Finance",
    ),
    SiteSummary(
        id="site-hr",
        name="Human Resources",
        description="Onboarding, benefits, policy, and org design documents.",
        web_url="https://novaretailgroup.sharepoint.com/sites/HR",
    ),
    SiteSummary(
        id="site-product",
        name="Product & Engineering",
        description="Roadmaps, RFCs, architecture docs, and release notes.",
        web_url="https://novaretailgroup.sharepoint.com/sites/Product",
    ),
    SiteSummary(
        id="site-marketing",
        name="Marketing",
        description="Campaign briefs, brand guidelines, and launch plans.",
        web_url="https://novaretailgroup.sharepoint.com/sites/Marketing",
    ),
]

DOCUMENTS: list[DocumentContent] = [
    DocumentContent(
        id="doc-q3-budget",
        name="Q3 2026 Budget Review.xlsx",
        site="Finance",
        library="Shared Documents",
        last_modified="2026-08-12T14:32:00Z",
        modified_by="Priya Natarajan",
        web_url="https://novaretailgroup.sharepoint.com/sites/Finance/Shared%20Documents/Q3%202026%20Budget%20Review.xlsx",
        snippet="Q3 spend is tracking 6% under budget, driven by lower logistics costs...",
        content=(
            "Q3 2026 Budget Review — Finance\n\n"
            "Total Q3 spend: $4.82M against a $5.15M budget (6.4% under).\n"
            "Key drivers:\n"
            "- Logistics & fulfillment: $1.1M actual vs $1.35M budget, due to the new "
            "regional warehouse consolidation completed in July.\n"
            "- Marketing: $860K actual vs $800K budget (7.5% over), driven by the "
            "accelerated back-to-school campaign spend.\n"
            "- Headcount/payroll: on plan at $2.1M.\n"
            "- Software & tools: $340K actual vs $380K budget, under due to a delayed "
            "Salesforce seat expansion (now slated for Q4).\n\n"
            "Risks for Q4: the warehouse consolidation savings are largely one-time; "
            "Q4 logistics costs are expected to normalize back toward $1.3M given peak "
            "holiday volume. Recommend holding $200K contingency against holiday freight "
            "surcharges."
        ),
    ),
    DocumentContent(
        id="doc-vendor-contract",
        name="Meridian Logistics - Master Service Agreement.pdf",
        site="Finance",
        library="Contracts",
        last_modified="2026-05-03T09:15:00Z",
        modified_by="David Chen",
        web_url="https://novaretailgroup.sharepoint.com/sites/Finance/Contracts/Meridian%20Logistics%20MSA.pdf",
        snippet="Term: 24 months, auto-renews unless either party gives 90 days notice...",
        content=(
            "Meridian Logistics — Master Service Agreement (Summary)\n\n"
            "Parties: Nova Retail Group, Inc. and Meridian Logistics LLC.\n"
            "Effective date: June 1, 2026. Term: 24 months, auto-renews for successive "
            "12-month periods unless either party gives 90 days written notice of "
            "non-renewal.\n"
            "Scope: Regional warehousing and last-mile fulfillment for the Western "
            "Region distribution network (CA, OR, WA, NV, AZ).\n"
            "Pricing: Tiered per-parcel fee starting at $3.85/parcel for volumes under "
            "50,000/month, stepping down to $3.20/parcel above 150,000/month.\n"
            "SLA: 98.5% on-time fulfillment measured monthly; service credits of 2% of "
            "monthly fees per 0.5% shortfall below SLA, capped at 10% of monthly fees.\n"
            "Termination for cause: either party may terminate with 30 days notice for "
            "uncured material breach.\n"
            "Renewal notice deadline for the current term: March 3, 2027."
        ),
    ),
    DocumentContent(
        id="doc-onboarding-guide",
        name="New Hire Onboarding Guide.docx",
        site="Human Resources",
        library="Shared Documents",
        last_modified="2026-07-20T11:00:00Z",
        modified_by="Maria Gutierrez",
        web_url="https://novaretailgroup.sharepoint.com/sites/HR/Shared%20Documents/New%20Hire%20Onboarding%20Guide.docx",
        snippet="Every new hire completes IT provisioning, benefits enrollment, and a 30/60/90 plan...",
        content=(
            "New Hire Onboarding Guide — Nova Retail Group\n\n"
            "Week 1: IT provisioning (laptop, SSO, email) is completed before day one "
            "by the hiring manager submitting the New Hire IT Request form at least 5 "
            "business days in advance. Day one includes a company overview session and "
            "benefits enrollment window (30 days to elect).\n"
            "Week 2-4: New hire meets with their manager to set a 30/60/90 day plan. "
            "All new hires complete the Code of Conduct and Data Privacy training "
            "modules in the LMS within the first 2 weeks.\n"
            "Benefits: Enrollment is open for 30 days from start date; medical, dental, "
            "and vision elections take effect the first of the month following 30 days "
            "of employment. 401(k) auto-enrolls at 3% after 60 days unless the employee "
            "opts out.\n"
            "Remote/hybrid policy: Corporate roles are hybrid, 3 days/week in-office "
            "(Tuesday, Wednesday, Thursday anchor days). Distribution center roles are "
            "on-site."
        ),
    ),
    DocumentContent(
        id="doc-pto-policy",
        name="PTO and Leave Policy.docx",
        site="Human Resources",
        library="Policies",
        last_modified="2026-01-15T08:00:00Z",
        modified_by="Maria Gutierrez",
        web_url="https://novaretailgroup.sharepoint.com/sites/HR/Policies/PTO%20and%20Leave%20Policy.docx",
        snippet="Full-time employees accrue 15 PTO days in year one, increasing at year 3 and 5...",
        content=(
            "PTO and Leave Policy — Nova Retail Group\n\n"
            "Full-time employees accrue PTO at the following rates: 15 days/year for "
            "years 0-2, 20 days/year for years 3-4, and 25 days/year at year 5+. PTO "
            "accrues monthly and can carry over up to 5 unused days into the next "
            "calendar year; anything beyond that is forfeited on December 31.\n"
            "Sick leave is separate from PTO: 8 days/year, does not carry over.\n"
            "Parental leave: 12 weeks paid for the primary caregiver, 6 weeks paid for "
            "the secondary caregiver, available after 90 days of employment.\n"
            "PTO requests of 3+ consecutive days require manager approval at least 2 "
            "weeks in advance except in the case of emergency."
        ),
    ),
    DocumentContent(
        id="doc-roadmap-h2",
        name="Product Roadmap H2 2026.pptx",
        site="Product & Engineering",
        library="Shared Documents",
        last_modified="2026-08-05T16:45:00Z",
        modified_by="Alex Kim",
        web_url="https://novaretailgroup.sharepoint.com/sites/Product/Shared%20Documents/Product%20Roadmap%20H2%202026.pptx",
        snippet="Three themes for H2: checkout speed, inventory accuracy, and mobile app parity...",
        content=(
            "Product Roadmap H2 2026 — Product & Engineering\n\n"
            "Theme 1 — Checkout speed: Ship one-click reorder and guest checkout "
            "improvements by end of Q3. Target: reduce checkout abandonment from 22% "
            "to under 15%.\n"
            "Theme 2 — Inventory accuracy: Roll out real-time inventory sync between "
            "the warehouse management system and the storefront by mid-Q4, eliminating "
            "the current 15-minute sync lag that causes overselling during flash sales.\n"
            "Theme 3 — Mobile app parity: Bring the mobile app to full feature parity "
            "with web (saved carts, loyalty points redemption, order tracking) before "
            "the holiday peak season, targeting a November 1 release freeze.\n"
            "Dependencies: Theme 2 blocks on the new WMS integration (owned by "
            "Platform team, tracked separately). Theme 3 is at risk if the iOS App "
            "Store review backlog extends past the historical 3-5 day window during "
            "the pre-holiday submission rush."
        ),
    ),
    DocumentContent(
        id="doc-bts-campaign",
        name="Back to School Campaign Brief.docx",
        site="Marketing",
        library="Campaigns",
        last_modified="2026-06-28T10:20:00Z",
        modified_by="Sam Okafor",
        web_url="https://novaretailgroup.sharepoint.com/sites/Marketing/Campaigns/Back%20to%20School%20Campaign%20Brief.docx",
        snippet="Accelerated launch to July 1 to get ahead of competitor promotions...",
        content=(
            "Back to School Campaign Brief — Marketing\n\n"
            "Objective: Drive a 20% YoY lift in back-to-school category revenue "
            "(backpacks, electronics, dorm essentials) across July and August.\n"
            "Launch date moved up from the original July 15 plan to July 1 in response "
            "to two competitors announcing early promotions in mid-June. This pulled "
            "forward roughly $60K of planned spend into July, which is the primary "
            "driver of the 7.5% marketing overage noted in the Q3 Budget Review.\n"
            "Channels: Paid social (40% of budget), email/lifecycle (25%), influencer "
            "partnerships (20%), in-app placements (15%).\n"
            "Results as of week 6: category revenue is up 24% YoY, ahead of the 20% "
            "target, with paid social delivering the strongest ROAS at 4.2x."
        ),
    ),
]

EMAILS: list[EmailContent] = [
    EmailContent(
        id="mail-1",
        subject="Q3 budget variance — need your read before Thursday's review",
        sender="Priya Natarajan <priya.natarajan@novaretailgroup.com>",
        received="2026-08-13T09:12:00Z",
        preview="Quick heads up before the finance review — marketing came in over on the back-to-school...",
        to=["jordan.blake@novaretailgroup.com"],
        body=(
            "Hi Jordan,\n\n"
            "Quick heads up before Thursday's Q3 finance review — marketing came in "
            "7.5% over on the back-to-school push (they pulled spend forward to July "
            "to beat competitor launches), but logistics is running well under budget "
            "from the warehouse consolidation, so we're net 6.4% under for the "
            "quarter overall.\n\n"
            "One thing I want your take on before I present: the logistics savings are "
            "mostly one-time. I don't want leadership to assume that run-rate holds "
            "into Q4 when peak holiday freight is going to push costs back up. Can we "
            "sync for 15 minutes before Thursday?\n\n"
            "Priya"
        ),
    ),
    EmailContent(
        id="mail-2",
        subject="Meridian Logistics renewal — decision needed by early March",
        sender="David Chen <david.chen@novaretailgroup.com>",
        received="2026-08-10T15:40:00Z",
        preview="Flagging the Meridian MSA renewal window while we still have runway to negotiate...",
        to=["jordan.blake@novaretailgroup.com", "priya.natarajan@novaretailgroup.com"],
        body=(
            "Jordan, Priya,\n\n"
            "Flagging early: the Meridian Logistics MSA auto-renews unless we give 90 "
            "days notice, and the current term's renewal window means our notice "
            "deadline is March 3, 2027. Given they've been a strong partner on SLA "
            "(consistently above the 98.5% threshold) but pricing has room to improve "
            "given our volume growth, I'd like to start renegotiating tiered pricing "
            "by December so we're not up against the deadline.\n\n"
            "Can we get 30 minutes on the calendar in the next two weeks to align on "
            "our target pricing ask before I loop in procurement?\n\n"
            "David"
        ),
    ),
    EmailContent(
        id="mail-3",
        subject="New hire start dates for September cohort",
        sender="Maria Gutierrez <maria.gutierrez@novaretailgroup.com>",
        received="2026-08-14T08:05:00Z",
        preview="Six new hires starting September 8th across Product, Ops, and CS...",
        to=["jordan.blake@novaretailgroup.com"],
        body=(
            "Hi Jordan,\n\n"
            "Six new hires are starting September 8th: two on your Ops team, three on "
            "Product, one in Customer Support. IT provisioning requests are due by "
            "September 1st for all six — can you confirm your two Ops hires' equipment "
            "requests are submitted? I don't see them in the queue yet.\n\n"
            "Also a reminder that with the hybrid policy, all six will need to start "
            "their 3-day in-office cadence (Tue/Wed/Thu) from day one.\n\n"
            "Maria"
        ),
    ),
    EmailContent(
        id="mail-4",
        subject="Re: Inventory sync lag — WMS integration timeline",
        sender="Alex Kim <alex.kim@novaretailgroup.com>",
        received="2026-08-11T13:22:00Z",
        preview="Platform team confirmed the WMS integration is on track for mid-Q4, but flagged a risk...",
        to=["jordan.blake@novaretailgroup.com"],
        body=(
            "Jordan,\n\n"
            "Following up from standup — Platform confirmed the real-time WMS "
            "integration (the thing that fixes our 15-minute inventory sync lag) is "
            "still on track for mid-Q4, but they flagged a risk: it depends on a "
            "warehouse management system API upgrade that Meridian Logistics needs to "
            "ship on their end first. Might be worth raising with David since he owns "
            "the Meridian relationship — if their upgrade slips, our Theme 2 roadmap "
            "commitment slips with it.\n\n"
            "Alex"
        ),
    ),
]

CALENDAR_EVENTS: list[CalendarEvent] = [
    CalendarEvent(
        id="evt-1",
        subject="Q3 Finance Review",
        start="2026-08-15T15:00:00Z",
        end="2026-08-15T16:00:00Z",
        organizer="Priya Natarajan",
        attendees=["Jordan Blake", "Priya Natarajan", "David Chen"],
        location="Conf Room 4B / Teams",
        body="Quarterly budget review — walk through variance by department, discuss Q4 contingency planning.",
    ),
    CalendarEvent(
        id="evt-2",
        subject="Meridian Logistics renewal prep",
        start="2026-08-20T18:00:00Z",
        end="2026-08-20T18:30:00Z",
        organizer="David Chen",
        attendees=["Jordan Blake", "David Chen", "Priya Natarajan"],
        location="Teams",
        body="Align on target pricing ask ahead of December renegotiation kickoff. See MSA summary in Finance > Contracts.",
    ),
    CalendarEvent(
        id="evt-3",
        subject="September Cohort Onboarding Kickoff",
        start="2026-09-08T14:00:00Z",
        end="2026-09-08T15:00:00Z",
        organizer="Maria Gutierrez",
        attendees=["Jordan Blake", "Maria Gutierrez", "Alex Kim"],
        location="Main Office - Town Hall",
        body="Welcome session for the six new hires starting September 8th.",
    ),
    CalendarEvent(
        id="evt-4",
        subject="Product Roadmap H2 Sync",
        start="2026-08-18T17:00:00Z",
        end="2026-08-18T17:45:00Z",
        organizer="Alex Kim",
        attendees=["Jordan Blake", "Alex Kim"],
        location="Teams",
        body="Review Theme 2 (inventory accuracy) risk given the Meridian WMS API dependency.",
    ),
]

TEAMS_MESSAGES: list[TeamsMessage] = [
    TeamsMessage(
        id="msg-1",
        channel="General",
        team="Operations",
        sender="Priya Natarajan",
        posted="2026-08-13T09:05:00Z",
        text="Posted the Q3 budget numbers to the Finance site if anyone wants a look before Thursday's review.",
    ),
    TeamsMessage(
        id="msg-2",
        channel="Roadmap",
        team="Product & Engineering",
        sender="Alex Kim",
        posted="2026-08-11T13:10:00Z",
        text="Heads up: Theme 2 (inventory sync) timeline has a soft dependency on Meridian shipping a WMS API upgrade. Flagging in case it needs escalation.",
    ),
    TeamsMessage(
        id="msg-3",
        channel="General",
        team="Operations",
        sender="Maria Gutierrez",
        posted="2026-08-14T08:10:00Z",
        text="September cohort start date is confirmed for the 8th. IT requests due Sept 1 — Jordan, can you double check your two Ops hires are in the queue?",
    ),
    TeamsMessage(
        id="msg-4",
        channel="Campaign Wins",
        team="Marketing",
        sender="Sam Okafor",
        posted="2026-08-09T11:30:00Z",
        text="Back to school campaign is at +24% YoY through week 6, beating our 20% target. Paid social is carrying it at 4.2x ROAS.",
    ),
]
