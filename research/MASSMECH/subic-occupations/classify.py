import re
import unicodedata as ud

# Title rules in order of precedence. Only assign broad occupation groups.
GROUPS = {
    1:'Managers', 2:'Professionals', 3:'Technicians and associate professionals',
    4:'Clerical support workers', 5:'Service and sales workers',
    6:'Skilled agricultural, forestry and fishery workers',
    7:'Craft and related trades workers', 8:'Plant and machine operators and assemblers',
    9:'Elementary occupations', 0:'Armed forces occupations', -1:'Unresolved'
}
RULES = [
    (-1, r'^(?:TRAINEE|INTERN|OJT|APPRENTICE|STUDENT)\b|\b(?:OJT|INTERN|INTERNSHIP|STUDENT|APPRENTICE|MANAGEMENT TRAINEE)\b'),
    (1, r'\b(?:MANAGERS?|DIRECTOR|PRESIDENT|CEO|CFO|COO|GENERAL MANAGER|CHIEF EXECUTIVE)\b'),
    (5, r'\b(?:HOUSEKEEPING SUPERVISOR|RESTAURANT SUPERVISOR|F AND B SUPERVISOR|SECURITY SUPERVISOR|POOL ATTENDANT|CADDIE)\b'),
    (3, r'\b(?:FOREMAN|FOREMEN|SUPERVISORS?|PRODUCTION LEADER|LINE LEADER|HEAD OF|SAFETY OFFICER|POLLUTION CONTROL OFFICER|BUYER|PURCHASER|PURCHASING OFFICER|PROCUREMENT OFFICER|SALES REPRESENTATIVE|SALES EXECUTIVE|SALES ACCOUNT EXECUTIVE|EXECUTIVE ASSISTANT|DRAFTSMAN|DRAFTSPERSON|DRAUGHTSMAN|CAD OPERATOR|CAD DESIGNER|BROKER|BOOKKEEPER)\b'),
    (2, r'\b(?:ENGINEERS?|ARCHITECT|AUDITOR|ACCOUNTANTS?|NURSES?|PHARMACIST|TEACHERS?|PROFESSORS?|INSTRUCTORS?|DOCTOR|PHYSICIAN|DENTIST|LAWYER|ATTORNEY|INTERPRETERS?|TRANSLATORS?|PROGRAMMERS?|SOFTWARE DEVELOPER|WEB DEVELOPER|PHYSICAL THERAPIST|OCCUPATIONAL THERAPIST|PHYSIOTHERAPIST|GUIDANCE COUNSELOR|LIBRARIAN|CHEF|ANALYST|DESIGNER|NUTRITIONIST|DIETITIAN|SURVEYOR|SOCIAL WORKER)\b'),
    (9, r'\b(?:KITCHEN (?:HELPER|STEWARD|CREW|STAFF)|CLEANER|JANITOR|JANITRESS|ROOM (?:BOY|ATTENDANT)|HOUSEKEEPING(?: (?:ATTENDANT|STAFF|CREW))?|DISHWASHER|STEWARD|BUSBOY|GARDENER|BELLMAN|BELLBOY|LABOU?RER|UTILITY (?:STAFF|WORKER|MAN)|PORTER|MESSENGER|LOADER|UNLOADER|PACKER|CARGO HANDLER|DRIVER HELPER|HELPERS?)\b'),
    (5, r'\b(?:CASHIERS?|STORE CREW|SERVICE CREW|SALES (?:CLERK|STAFF|LADY|ASSOCIATE|PROMOTER|PERSON|ATTENDANT|CREW|COUNTER|MAN|WOMAN)|MERCHANDISER|COOKS?|BARTENDER|BARISTA|WAITER|WAITRESS|FOOD (?:ATTENDANT|SERVER|HANDLER)|DINING (?:STAFF|CREW|ATTENDANT)|HOSTESS|SERVICE HOST|LIFEGUARD|SECURITY (?:GUARD|OFFICER|STAFF|ASSISTANT)|INTERNAL SECURITY|MASSAGE THERAPIST|HAIRDRESSER|BARBER|CAREGIVER|GAS ATTENDANT|PUMP ATTENDANT|STORE ATTENDANT|SHOP ASSISTANT|HOUSEKEEPER)\b'),
    (4, r'\b(?:CLERKS?|OFFICE (?:STAFF|ASSISTANT|WORKER|PERSONNEL)|FRONT (?:OFFICE|DESK)|RECEPTIONIST|SECRETARY|ENCODER|DOCUMENT (?:CONTROL|CONTROLLER)|(?:ADMIN(?:ISTRATIVE)?|ACCOUNTING|BILLING|FINANCE|HR|HUMAN RESOURCE[S]?|PAYROLL|WAREHOUSE|INVENTORY|PURCHASING|SHIPPING|IMPEX|TREASURY|LOGISTICS) (?:STAFF|ASSISTANT|AIDE|PERSONNEL)|WAREHOUSEMAN|STOREMAN|STOCKMAN|PRODUCTION PLANNER|PLANNING STAFF|INVENTORY CONTROL STAFF|SHIPPING PROCESSOR|IMPORT EXPORT STAFF|ACCOUNTING ASSOCIATE|PROCUREMENT STAFF|CUSTOMER SERVICE REPRESENTATIVE|CALL CENTER AGENT|TELEPHONE OPERATOR|CASH OFFICE|TIMEKEEPER|TELLER)\b'),
    (7, r'\b(?:WELDERS?|MACHINISTS?|CARPENTERS?|MASONS?|PAINTERS?|PLUMBERS?|ELECTRICIANS?|LINEMAN|MECHANICS?|FITTERS?|FABRICATORS?|BAKERS?|BUTCHERS?|TAILOR|SEAMSTRESS|GOLDSMITH|PLATERO|POLISHER|RIGGER|AIRCON TECHNICIAN|REFRIGERATION TECHNICIAN|AUTO TECHNICIAN|ELECTRICAL MAINTENANCE|MECHANICAL MAINTENANCE|MILLWRIGHT|PIPEFITTER|TILE SETTER|BODY REPAIRMAN|DENTAL TECHNICIAN)\b'),
    (8, r'\b(?:DRIVERS?|ASSEMBLER|SEWER|MACHINE OPERATORS?|PRODUCTION OPERATORS?|ASSEMBLY OPERATOR|FORKLIFT OPERATORS?|CRANE OPERATORS?|HEAVY EQUIPMENT OPERATORS?|BOILER OPERATOR|STP OPERATOR|CNC OPERATOR|SEWING MACHINE OPERATOR|PLANT OPERATOR|TRUCK OPERATOR|EXCAVATOR OPERATOR|MIXER OPERATOR|WATER TREATMENT OPERATOR|DUMP TRUCK OPERATOR|LAUNDRY ATTENDANT)\b'),
    (3, r'\b(?:TECHNICIANS?|TECHNOLOGIST|QUALITY (?:ASSURANCE|CONTROL) INSPECTOR|QA (?:QC )?INSPECTOR|QC INSPECTOR|QUALITY CONTROLLER|IT STAFF|IT SUPPORT|COMPUTER SUPPORT|SALES AGENT|PHARMACY ASSISTANT|NURSING ASSISTANT|SAFETY INSPECTOR|INSPECTOR|MARKETING ASSISTANT|ACCOUNTING OFFICER|ACCOUNTING LEADER|ACCOUNTING HEAD|TEACHING ASSISTANT)\b'),
    (6, r'\b(?:FARMER|FISHERMAN|FORESTER|HORTICULTURIST)\b'),
]
def occupation(title):
    if len(title)>80:
        return -1
    for code, pattern in RULES:
        if re.search(pattern,title):
            return code
    return -1

EXTERNAL = r'\b(?:olongapo|pampanga|manila|makati|quezon city|pasay|pasig|clark|angeles city|iba[, ]+zambales|orani|bataan|balanga|bulacan|laguna|cavite|cebu|davao|tarlac|taguig|mandaluyong|parañaque|outside (?:the )?subic|outside (?:the )?freeport|any (?:part|area) of (?:the )?(?:philippines|luzon))\b'
LOCAL = r'\b(?:sbfz|sbma|subic bay|subic freeport|freeport zone|subic gateway|cubi point|el kabayo)\b'
def geography(s):
    if re.search(EXTERNAL,s):
        return 'external_signal'
    if re.search(LOCAL,s):
        return 'local_signal'
    return 'unmarked'

def normalized(s):
    s = ud.normalize('NFKC',s.lower())
    return ' '.join(s.split())

JUNIOR = r'\b(?:junior|jr\.?)\s*-?\s*(?:high|/\s*senior high)\b|\bj\.?\s*h\.?\s*s\b|\bgr(?:ade)?\.?\s*10\b'
SENIOR = r'\b(?:senior|sr\.?)\s*-?\s*high\b|\bs\.?\s*h\.?\s*s\b|\bgr(?:ade)?\.?\s*12\b'
GENERIC = r'\b(?:high[ -]*school|h\.?\s*s\.?\s*(?:grad|level|diploma)|hsg|secondary school|high\s*/\s*senior|high\s*/\s*(?=high school))\b'
K12 = r'\bk\s*(?:[-–]|to)?\s*12\b'
TRADE = r'\b(?:voc(?:ational)?|trade school|tech(?:nical)? (?:courses?|school)|tesda|nc\s*[- ]?(?:ii|iii|iv|2|3|4)|national certificate|short course|associate degree|associate course|two[- ]year course|2[- ]year course|culinary school|technical training)\b'
DEGREE = r'\b(?:bachelor(?:[’\']?s)?\s*(?:degree|of|in)|master[’\']?s degree|college (?:grad(?:uate)?s?|degree|diploma)|(?:graduat(?:e|ed)|grad) (?:from|of|in) (?:a |any |the )?(?:(?:four|4)(?:\s*\(4\))?[- ]?years?|college|b\.?\s*s\.?|b\.?\s*a\.?|bachelor)|(?:bs[a-z]{0,5}|b\.?\s*s\.?\s*\w+|four[- ]year (?:college )?course|4[- ]year (?:college )?course) grad(?:uate)?|(?:four|4)(?:\s*\(4\))?[- ]?years? (?:college )?(?:course )?grad(?:uate)?|degree holder|university graduate|graduate of any (?:college|university) course)\b'
LEVEL = r'\b(?:college (?:level|undergrad(?:uate)?|student|education|units?|graduate level)|undergrad(?:uate)?(?: in college)?|(?:[1-4](?:st|nd|rd|th)?|first|second|third|fourth|one|two|three|four)\s*(?:\([1-4]\))?\s*[- ]?years?\s*(?:(?:in|of|at)\s+(?:college|university)|college)|(?:finished|completed|attended|reached) (?:some |at least )?college|some college|college/graduate)\b'
SCHOOL = r'\b(?:graduat(?:e|ed)|grad|school|college|course|bachelor|degree|diploma|education|university|tertiary|secondary|elementary|postsecondary|undergrad(?:uate)?|academic|b\.?s\.?|b\.?a\.?|[1-4][- ]year (?:college|course))\b'
PREF = r'\b(?:prefer(?:red|ably|able|ence|s)?|an? (?:added )?(?:advantage|plus|asset)|advantage(?:ous)?|desirable|optional|an? edge|not (?:a |necessarily )?(?:required|necessary|must)|but not (?:required|necessary)|a bonus)\b'
WAIVER = r'\b(?:or (?:its |an? |the )?(?:equivalent |similar |relevant |related |work |working |prior |professional |\d+ years? (?:of )?)*experience|in lieu of (?:a |the )?(?:degree|education)|equivalent (?:work |relevant )?experience|no (?:formal )?education required|any educational background)\b'
ALT = r'\b(?:or|and/or|either|equivalent|also (?:welcome|accepted|considered)|can also apply)\b|/'
EXPERIENCE = r'\b(?:work(?:ing)? experience|experience(?:d)?|exp\.?|years? in (?:the |a )?(?:same|similar|related)|years? (?:of )?service)\b'
EXP_OPTION = r'\b(?:no (?:prior |work |working )?experience|with or without (?:work |working )?experience|experience (?:is )?(?:not required|not necessary|optional|preferred|an advantage|a plus)|preferably with (?:work |working )?experience|fresh graduates? (?:are )?(?:welcome|encouraged|accepted|may|can))\b'
GRADE = r'\b(?:grad(?:uate)?s?|graduated|completed|diploma|completion|finished|completer|pass(?:ed)?)\b'
def has(pattern, text):
    return bool(re.search(pattern,text))

def clauses(text):
    text = re.sub(r'\b(?:all applicants are advised to submit|for submission of job applications|for submission of applications|for those who do not have access to the internet|interested applicants (?:may|can|should)|please submit|submit your (?:resume|application)|how to apply)\b.*','',text)
    text = re.sub(r'\b(?:fresh|newly|recent|new) graduat(?:e|es|ed)\b(?: (?:are |is )?(?:welcome|encouraged|accepted|may apply|can apply)(?: to apply)?)?', '',text)
    return [s.strip() for s in re.split(r'[;•●▪♦Øø]|(?<!\b(?:hr|sr|jr|mr|ms|bs|ba))\.\s+|\s+[–—]\s+|\s+-\s+|,\s+(?=(?:preferably|with |must |at least |ability |knowledge |can |willing |has |able |good |male|female))',text) if s.strip()]

def education(text):
    text = text.replace('high /senior high school', 'high school / senior high school')
    text = text.replace('senior high level/ college level or graduate','senior high level/ college level or college graduate')
    text = re.sub(r'\b(?:hs|h\.s\.)\s+grad\b','high school graduate',text)
    text = re.sub(r'\b(?:any )?4[- ]year college graduate\b','college graduate',text)
    text = re.sub(r'\b(?:two|2)(?:\s*\(2\))?[- ]?years?\s+(?:college )?(?:graduate|course)\b','2 year course',text)
    flags = dict(junior=has(JUNIOR,text),senior=has(SENIOR,text),k12=has(K12,text),
                 generic=has(GENERIC,re.sub(JUNIOR+'|'+SENIOR,' ',text)),trade=has(TRADE,text),
                 experience=has(EXPERIENCE,text),exp_optional=has(EXP_OPTION,text))
    flags.update(preference=False,alternative=False,waiver=False,unspecified=False)
    flags['explicit_degree'] = False
    flags['literal_grade'] = has(r'\bgr(?:ade)?\.?\s*(?:10|12)\b',text)
    levels = set()
    for s in clauses(text):
        if not has('|'.join([JUNIOR,SENIOR,GENERIC,K12,TRADE,SCHOOL]),s):
            continue
        if has(r'\b(?:school year|school setting|school teacher|school principal|school nurse|school program|school curriculum|school environment|educational institution|educational materials|school children|college students|train(?:ing)? (?:and )?education|degree of (?:accuracy|proficiency|initiative|integrity|independence|flexibility|confidentiality))\b',s):
            continue
        if has(r'\b(?:is|are) (?:also )?(?:encouraged|welcome|accepted) to apply\b',s):
            flags['alternative']=True
        if has(PREF,s):
            flags['preference']=True
            if not has(r'\b(?:must|at least|required|minimum)\b',s) and not has(r'\bpreferably\b',s):
                continue
            if s.startswith('preferably'):
                continue
            s = re.split(r'\bpreferably\b',s)[0]
            if has(PREF,s):
                flags['unspecified']=True
                continue
        if has(WAIVER,s):
            flags['waiver']=True
        if has(ALT,s):
            flags['alternative']=True
        choices = set()
        if has(r'\belementary\b',s):
            choices.add('elementary')
        if has(JUNIOR,s):
            choices.add('junior_complete' if has(GRADE,s) else 'junior_level')
        if has(SENIOR,s):
            choices.add('senior_complete' if has(GRADE,s) else 'senior_level')
        if has(GENERIC,re.sub(JUNIOR+'|'+SENIOR,' ',s)):
            choices.add('generic_complete' if has(GRADE,s) else 'generic_level')
        if has(K12,s):
            choices.add('k12')
        if has(TRADE,s):
            choices.add('trade')
        if has(DEGREE,s):
            choices.add('degree')
            flags['explicit_degree'] = True
        elif has(r'\b(?:graduat(?:e|ed) (?:of|in) (?:any |a )?(?:[a-z]+ )?engineering(?: courses?)?|engineering graduate|(?:bs[a-z]{1,5}|beed|bs in [a-z ]+) graduate|graduate of (?:any )?4 to 5[- ]year courses?)\b',s):
            choices.add('degree')
        if has(LEVEL,s):
            choices.add('college_level')
        if not choices:
            if has(r'\b(?:graduate|grad|degree|college|school|course|diploma|bachelor|university|secondary|tertiary|b\.?s\.?|b\.?a\.?)\b',s):
                flags['unspecified']=True
            continue
        if has(r'\b(?:for (?:those|the ones) (?:with|without)|if (?:with|without)|unless|in case of)\b',s):
            flags['unspecified']=True
        if len(choices)>1 and not has(ALT,s):
            if choices=={'trade','generic_complete'} or choices=={'trade','senior_complete'}:
                flags['unspecified']=True
            elif choices=={'degree','college_level'}:
                flags['unspecified']=True
        if 'degree' in choices and has(r'\b(?:any |other )?related courses?\b',s) and has(ALT,s) and 'trade' not in choices:
            flags['unspecified']=True
        if 'degree' in choices and has(r'\b(?:technical (?:course|training)|vocational|associate|diploma|short course|equivalent qualification)\b',s) and has(ALT,s):
            choices.add('trade')
        levels.update(choices)
    flags['route_set']='|'.join(sorted(levels))
    if has(r'\b(?:bachelor(?:[’\']?s)? degree or diploma|college graduate or equivalent)\b',text):
        flags['unspecified']=True
    if flags['waiver']:
        result='experience_waiver'
    elif flags['unspecified'] and not levels:
        result='unclear'
    elif not levels:
        result='preference_only' if flags['preference'] else 'unmentioned'
    elif len(levels)>1 and not flags['alternative']:
        result='unclear'
    else:
        order = ['elementary','junior_level','junior_complete','generic_level','generic_complete','senior_level','senior_complete','k12','trade','college_level','degree']
        result=next(x for x in order if x in levels)
        if result=='trade' and has(r'\b(?:bachelor(?:[’\']?s)? degree or diploma)\b',text):
            result='unclear'
        if result=='degree' and flags['unspecified']:
            result='unclear'
        if result=='senior_complete' and has(r'\b(?:is|are) (?:also )?(?:encouraged|welcome|accepted) to apply\b',text):
            result='unclear'
        if result in ('senior_complete','senior_level','k12') and 'trade' in levels:
            result='trade_or_senior'
    flags['floor']=result
    return flags
