import csv, re, collections
from pathlib import Path
rows=list(csv.DictReader(Path("dataset/marketing_requests.csv").open(encoding="utf-8")))

def classify(q: str):
    reasons=[]
    ql=q.lower()
    if re.search(r"\b(image|photo|still|picture|carousel|thumbnail|creative asset)\b", ql) or re.search(r"\bwhat (does|do) .{0,40}(show|depict|look)\b", ql):
        reasons.append("image_specific")
    if re.search(r"\b(video|opening shot|opening scene|playback|timestamp|first \d+ ?s|frame at|cut to|watch window)\b", ql):
        reasons.append("video_opening_or_playback")
    if re.search(r"\b(redesign|new creative|creative brief|rewrite (the )?(headline|copy|cta)|propose (a )?headline)\b", ql):
        reasons.append("creative_redesign")
    if re.search(r"\b(language|spanish|french|german|portuguese|localized|localisation|localization|translation|bilingual)\b", ql):
        reasons.append("language_creative")
    if re.search(r"\b(peer|competitor|rival brand|similar (company|advertiser|brand))\b", ql):
        reasons.append("peer_creative")
    if re.search(r"\b(a/?b|ab test|test next|propose (an? )?(test|experiment)|hold fixed|what would you (test|compare))\b", ql):
        reasons.append("experiment_design")
    constraintish = len(re.findall(r"\b(must|cannot|only if|unless|provided that|as long as|do not|avoid|cap|ceiling|floor|increment|booking)\b", ql))
    if constraintish >= 3 and len(q) > 220:
        reasons.append("complex_nl_constraints")
    if re.search(r"\b(why|explain|justify|what (in|about) the (creative|image|video|copy))\b", ql) and re.search(r"\b(image|video|creative|copy|headline|cta|scene)\b", ql):
        reasons.append("evidence_grounded_synthesis")
    return reasons

ai=det=0
by=collections.Counter()
for r in rows:
    reasons=classify(r.get("question") or "")
    if reasons:
        ai+=1
        for x in reasons: by[x]+=1
    else:
        det+=1
print("ai",ai,"det",det)
print(dict(by))
print("est_calls", ai*2.5, "est_cost", round(ai*0.0041,2))
