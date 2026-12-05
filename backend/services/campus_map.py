"""Stylised game maps of NYU campuses (north is up, 56 x 36 grid units).

Layouts are simplified, not surveys. Building uses are illustrative so the simulation has
somewhere sensible to send students. Each map assigns every facility role exactly once.
"""

from models.campus_run import FACILITY_ROLES, CampusLocation, CampusMap, Road

L = CampusLocation

TANDON_MAP = CampusMap(
    campus_id="nyu_tandon",
    width=56,
    height=36,
    note="Stylised layout of MetroTech Center, Downtown Brooklyn; building uses are illustrative.",
    roads=[
        Road(name="Johnson St", x=0, y=6, w=56, h=2),
        Road(name="Willoughby St", x=0, y=31, w=56, h=2),
        Road(name="Jay St", x=8, y=0, w=2, h=36),
        Road(name="Bridge St", x=44, y=0, w=2, h=36),
    ],
    locations=[
        L(id="othmer", name="Othmer Residence Hall", short="Othmer", kind="residence", role="residence",
          x=22, y=0, w=12, h=5, blurb="Tandon's residence hall on Johnson St."),
        L(id="jacobs", name="Jacobs Academic Building", short="Jacobs", kind="academic", role="lectures",
          x=11, y=9, w=10, h=7, blurb="Large lecture halls and classrooms."),
        L(id="dibner", name="Bern Dibner Library", short="Dibner", kind="library", role="library",
          x=22, y=9, w=9, h=7, blurb="Main study space; late-night study during midterms and finals."),
        L(id="rogers", name="Rogers Hall MakerSpace", short="Rogers", kind="makerspace", role="labs",
          x=32, y=9, w=11, h=7, blurb="Labs and the MakerSpace, where design and capstone projects get built."),
        L(id="commons", name="MetroTech Commons", short="Commons", kind="green", role="commons",
          landmark="fountain", x=11, y=18, w=32, h=6,
          blurb="The open plaza at the centre of campus; where students gather and rallies form."),
        L(id="dining", name="Campus Dining Hall", short="Dining", kind="dining", role="dining",
          x=11, y=25, w=10, h=5, blurb="Main meal-plan dining hall."),
        L(id="services", name="2 MetroTech Student Services", short="2 MetroTech", kind="services",
          role="services", x=22, y=25, w=12, h=5,
          blurb="Advising, financial aid, global services and the wellness counsellor."),
        L(id="wunsch", name="Wunsch Building", short="Wunsch", kind="academic", role="events",
          x=35, y=25, w=8, h=5, blurb="Student events, clubs and student-government meetings."),
        L(id="jay370", name="370 Jay Street", short="370 Jay", kind="academic", role="studios",
          x=0, y=18, w=7, h=8, blurb="Studios, media labs and classrooms on Jay St."),
        L(id="subway", name="Jay St-MetroTech Station", short="Subway", kind="transit", role="transit",
          x=0, y=28, w=7, h=3, blurb="A, C, F and R trains; how commuters arrive and leave."),
        L(id="offcampus", name="Downtown Brooklyn apartments", short="Off-campus", kind="residence",
          role="offcampus", x=47, y=14, w=9, h=10, blurb="Shared apartments east of Bridge St."),
    ],
)

WSQ_MAP = CampusMap(
    campus_id="nyu_wsq",
    width=56,
    height=36,
    note="Stylised layout around Washington Square Park, Greenwich Village; building uses are illustrative.",
    roads=[
        Road(name="Washington Sq N", x=0, y=4, w=56, h=2),
        Road(name="W 4th St", x=0, y=22, w=56, h=2),
        Road(name="MacDougal St", x=6, y=0, w=2, h=36),
        Road(name="Washington Sq E", x=30, y=0, w=2, h=36),
        Road(name="Broadway", x=48, y=0, w=2, h=36),
    ],
    locations=[
        L(id="park", name="Washington Square Park", short="Washington Sq Park", kind="green", role="commons",
          landmark="arch", x=8, y=6, w=22, h=16,
          blurb="The heart of campus: the arch, the fountain and every rally NYU has ever had."),
        L(id="weinstein", name="Weinstein Hall", short="Weinstein", kind="residence", role="residence",
          x=33, y=0, w=10, h=4, blurb="First-year residence hall near the park."),
        L(id="silver", name="Silver Center", short="Silver", kind="academic", role="lectures",
          x=32, y=7, w=8, h=6, blurb="Lecture halls and classrooms on Washington Sq E."),
        L(id="bobst", name="Bobst Library", short="Bobst", kind="library", role="library",
          x=32, y=15, w=8, h=7, blurb="NYU's main library on the south-east corner of the park."),
        L(id="stern", name="Stern School of Business (KMC)", short="Stern", kind="academic",
          x=41, y=15, w=7, h=7, blurb="Kaufman Management Center, home of Stern undergrad classes."),
        L(id="wwh", name="Warren Weaver Hall labs", short="Warren Weaver", kind="makerspace", role="labs",
          x=41, y=7, w=7, h=6, blurb="Computer labs for math and computer science."),
        L(id="kimmel", name="Kimmel Center", short="Kimmel", kind="academic", role="events",
          x=8, y=24, w=9, h=7, blurb="Student centre: clubs, events and student-government meetings."),
        L(id="dining", name="Campus Dining Hall", short="Dining", kind="dining", role="dining",
          x=18, y=24, w=8, h=7, blurb="Main meal-plan dining hall."),
        L(id="health", name="Student Health Center", short="Health Ctr", kind="services", role="services",
          x=50, y=6, w=6, h=8, blurb="Counselling, wellness and student services on Broadway."),
        L(id="tisch", name="Tisch studios", short="Tisch", kind="academic", role="studios",
          x=50, y=15, w=6, h=7, blurb="Studios and rehearsal rooms on Broadway."),
        L(id="w4th", name="W 4th St Station", short="Subway", kind="transit", role="transit",
          x=0, y=24, w=6, h=5, blurb="A, C, E, B, D, F and M trains."),
        L(id="offcampus", name="East Village apartments", short="Off-campus", kind="residence",
          role="offcampus", x=50, y=24, w=6, h=12, blurb="Shared apartments east of Broadway."),
    ],
)

ABU_DHABI_MAP = CampusMap(
    campus_id="nyu_abu_dhabi",
    width=56,
    height=36,
    theme="desert",
    note="Stylised layout of the Saadiyat Island campus; building names and uses are illustrative.",
    roads=[
        Road(name="Campus Loop N", x=0, y=2, w=56, h=2),
        Road(name="Campus Loop S", x=0, y=31, w=56, h=2),
        Road(name="West Gate", x=2, y=0, w=2, h=36),
        Road(name="East Gate", x=52, y=0, w=2, h=36),
    ],
    locations=[
        L(id="highline", name="The Highline", short="Highline", kind="green", role="commons", landmark="highline",
          x=6, y=15, w=44, h=5,
          blurb="Raised garden walkway linking the whole campus; where students meet and gather."),
        L(id="residences", name="Campus Residences", short="Residences", kind="residence", role="residence",
          x=6, y=5, w=10, h=8, blurb="On-campus residence halls; nearly every undergrad lives here."),
        L(id="campus_center", name="Campus Center", short="Campus Ctr", kind="academic", role="events",
          x=18, y=5, w=10, h=8, blurb="Student life, clubs, the gym and student-government meetings."),
        L(id="dining", name="Dining Hall", short="Dining", kind="dining", role="dining",
          x=30, y=5, w=8, h=8, blurb="Main dining hall."),
        L(id="library", name="NYUAD Library", short="Library", kind="library", role="library",
          x=40, y=5, w=10, h=8, blurb="Library and late-night study rooms."),
        L(id="arts", name="Arts Center", short="Arts Ctr", kind="academic", role="studios",
          x=6, y=22, w=10, h=8, blurb="Theatres, studios and rehearsal rooms."),
        L(id="academic", name="Academic Buildings", short="Classrooms", kind="academic", role="lectures",
          x=18, y=22, w=10, h=8, blurb="Lecture halls and seminar rooms."),
        L(id="labs", name="Science & Engineering Labs", short="Labs", kind="makerspace", role="labs",
          x=30, y=22, w=9, h=8, blurb="Teaching labs and the engineering design studio."),
        L(id="wellness", name="Health & Wellness Center", short="Wellness", kind="services", role="services",
          x=41, y=22, w=9, h=8, blurb="Counselling, health services, advising and financial aid."),
        L(id="bus", name="Campus bus stop", short="Bus", kind="transit", role="transit",
          x=6, y=33, w=10, h=3, blurb="Shuttles and buses to the city."),
        L(id="offcampus", name="Abu Dhabi city (off campus)", short="Off-campus", kind="residence",
          role="offcampus", x=40, y=33, w=10, h=3, blurb="Family homes and apartments in the city."),
    ],
)

SHANGHAI_MAP = CampusMap(
    campus_id="nyu_shanghai",
    width=56,
    height=36,
    note="Stylised layout of the Qiantan campus in Pudong; building names and uses are illustrative.",
    roads=[
        Road(name="North Rd", x=0, y=5, w=56, h=2),
        Road(name="South Rd", x=0, y=29, w=56, h=2),
        Road(name="West Rd", x=8, y=0, w=2, h=36),
        Road(name="East Rd", x=46, y=0, w=2, h=36),
    ],
    locations=[
        L(id="residence", name="Jinqiao Residence Hall", short="Jinqiao Res", kind="residence", role="residence",
          x=12, y=0, w=14, h=4, blurb="Residence hall a shuttle ride from campus; most students live here."),
        L(id="academic", name="Academic Building", short="Classrooms", kind="academic", role="lectures",
          x=11, y=8, w=11, h=7, blurb="Lecture halls and seminar rooms."),
        L(id="library", name="Library", short="Library", kind="library", role="library",
          x=23, y=8, w=10, h=7, blurb="Library and study rooms."),
        L(id="labs", name="Science & Engineering Labs", short="Labs", kind="makerspace", role="labs",
          x=34, y=8, w=11, h=7, blurb="Teaching labs and the makerspace."),
        L(id="green", name="Campus Green", short="Green", kind="green", role="commons", landmark="fountain",
          x=11, y=17, w=34, h=5, blurb="The central courtyard where students gather."),
        L(id="dining", name="Dining Hall", short="Dining", kind="dining", role="dining",
          x=11, y=23, w=10, h=5, blurb="Main dining hall."),
        L(id="wellness", name="Health & Wellness Center", short="Wellness", kind="services", role="services",
          x=22, y=23, w=11, h=5, blurb="Counselling, advising, financial aid and global services."),
        L(id="student_life", name="Student Life Center", short="Student Life", kind="academic", role="events",
          x=34, y=23, w=11, h=5, blurb="Clubs, events and student-government meetings."),
        L(id="studios", name="Arts & Media Studios", short="Studios", kind="academic", role="studios",
          x=0, y=17, w=7, h=8, blurb="Studios and media labs."),
        L(id="metro", name="Metro station & shuttle stop", short="Metro", kind="transit", role="transit",
          x=0, y=26, w=7, h=3, blurb="Metro and the residence-hall shuttle."),
        L(id="offcampus", name="Pudong apartments", short="Off-campus", kind="residence", role="offcampus",
          x=49, y=12, w=7, h=12, blurb="Family homes and shared apartments."),
    ],
)

MAPS = {m.campus_id: m for m in (TANDON_MAP, WSQ_MAP, ABU_DHABI_MAP, SHANGHAI_MAP)}

for _map in MAPS.values():
    _roles = [location.role for location in _map.locations if location.role]
    assert sorted(_roles) == sorted(FACILITY_ROLES), f"{_map.campus_id} must fill every role once"
