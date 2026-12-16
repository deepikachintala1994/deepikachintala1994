"""Render the locked Deepika V2 dashboard from its approved original artwork.
The legacy SVG generator and metrics collector remain unchanged.
Only configured text or live metric values are drawn over the matching regions.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageSequence
import hashlib
import json
from datetime import date, timedelta
from collections import defaultdict
import argparse

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
CONFIG = ROOT / "config"
MASTER_PNG = ASSETS / "v2-approved-design.png"
MASTER_GIF = ASSETS / "v2-approved-motion.gif"
STATE = ASSETS / "v2-animation-state.json"

# Original locked artwork, 1600 x 900. Regions are taken directly from the
# approved preview and animation. No graphic is generated or redesigned.
REGIONS = {
    "v2-profile-header.gif": (32, 30, 1569, 206),
    "v2-python.png": (33, 216, 218, 263),
    "v2-sql.png": (227, 216, 411, 263),
    "v2-scikit-learn.png": (419, 216, 604, 263),
    "v2-tensorflow.png": (611, 216, 796, 263),
    "v2-tableau.png": (804, 216, 989, 263),
    "v2-aws.png": (997, 216, 1181, 263),
    "v2-pyspark.png": (1189, 216, 1374, 263),
    "v2-apache-kafka.png": (1382, 216, 1567, 263),
    "v2-profile-about.png": (32, 277, 375, 642),
    "v2-project-ecommerce-recommendation.gif": (394, 277, 780, 642),
    "v2-project-healthcare-disease-prediction.gif": (789, 277, 1174, 642),
    "v2-project-ev-autonomous-driving.gif": (1184, 277, 1570, 642),
    "v2-profile-statistics.png": (32, 654, 753, 828),
    "v2-profile-contributions.png": (764, 654, 1569, 828),
    "v2-social-linkedin.png": (32, 838, 797, 872),
    "v2-social-github.png": (804, 838, 1569, 872),
    "v2-profile-footer.gif": (32, 875, 1569, 884),
}
IDS = ("ecommerce-recommendation", "healthcare-disease-prediction", "ev-autonomous-driving")
# The approved asset already contains these fields. Avoid re-rendering them
# unless the corresponding editable JSON value actually changes.
BASE_PROFILE = {
    "name": "Deepika Chintala", "terminal_title": "deepika@github:~",
    "terminal_symbol": ">_", "roles": ["Machine Learning Engineer", "Data Scientist", "MLOps Engineer"],
    "tagline": "Building scalable ML solutions and data-driven products",
}
BASE_ABOUT = {
    "title": "About Me",
    "description": "Experienced Machine Learning Engineer with 10 years in the IT industry, specializing in Python, Machine Learning, AWS, and data-driven engineering. Focused on building scalable ML solutions, intelligent automation, end-to-end ML pipelines, and production-ready model deployments.",
}
BASE_FOCUS = {"title":"Key Focus Areas","items":["Machine Learning & Deep Learning","Data Science & Predictive Analytics","MLOps & Model Deployment","Python & SQL","AWS Cloud & ML Pipelines"]}
BASE_PROJECTS = [
    {"title": "E-commerce Recommendation System", "description": "Personalized product recommendations using Machine Learning.", "technologies": ["Python", "Scikit-learn", "PySpark", "Apache Kafka"], "status": "In Development"},
    {"title": "Healthcare Chronic Disease Prediction", "description": "Predicting chronic disease risk using clinical data.", "technologies": ["Python", "XGBoost", "Logistic Regression", "Apache Kafka", "Airflow DAGs"], "status": "Planned"},
    {"title": "EV Autonomous Driving", "subtitle": "Computer Vision", "description": "Vehicle perception and object detection using deep learning.", "technologies": ["Python", "TensorFlow", "MLflow", "FastAPI", "Grafana"], "status": "Planned"},
]
PANEL=(16,13,28)
CARD=(16,14,28)
BACK=(8,7,17)
HEADING="#E0C4FA"
PRIMARY="#F6F1FF"
SECONDARY="#D8D0E2"
MUTED="#BDAACE"
PURPLE="#A674DC"

def load(name):
    return json.loads((CONFIG / name).read_text(encoding="utf-8"))

def font(size, bold=False, mono=False):
    name=("DejaVuSansMono" if mono else "DejaVuSans")+("-Bold" if bold else "")+".ttf"
    return ImageFont.truetype(name, size)

def fitted(draw, text, box, size, min_size, fill, bold=False, mono=False, lines=1):
    """Text stays inside its original region when a configuration value changes."""
    x1,y1,x2,y2=box
    words=str(text).split()
    for s in range(size,min_size-1,-1):
        f=font(s,bold,mono)
        wrapped=[]
        line=""
        for word in words:
            test=(line+" "+word).strip()
            if line and draw.textlength(test,font=f)>x2-x1:
                wrapped.append(line);line=word
            else:
                line=test
        if line: wrapped.append(line)
        line_height=s+3
        if len(wrapped)<=lines and len(wrapped)*line_height<=y2-y1 and all(draw.textlength(l,font=f)<=x2-x1 for l in wrapped):
            for idx,l in enumerate(wrapped):
                draw.text((x1,y1+idx*line_height),l,font=f,fill=fill,anchor="lt")
            return
    f=font(min_size,bold,mono)
    # Keep final line within bounds rather than letting it overlap another section.
    kept=words[:]
    while kept:
        trial=" ".join(kept)+("…" if len(kept)<len(words) else "")
        if draw.textlength(trial,font=f)<=x2-x1:
            draw.text((x1,y1),trial,font=f,fill=fill,anchor="lt")
            return
        kept.pop()
    raise ValueError(f"Text does not fit in approved region: {text}")

def replace(draw, bounds, text, size, minimum, fill, bg=PANEL, bold=False, mono=False, lines=1):
    draw.rectangle(bounds,fill=bg)
    fitted(draw,text,(bounds[0],bounds[1]+1,bounds[2],bounds[3]),size,minimum,fill,bold,mono,lines)

def header(frame, profile):
    d=ImageDraw.Draw(frame)
    if profile.get("terminal_title") != BASE_PROFILE["terminal_title"]:
        replace(d,(112,40,800,58),profile["terminal_title"],15,12,HEADING,mono=True)
    if profile.get("terminal_symbol") != BASE_PROFILE["terminal_symbol"]:
        replace(d,(50,84,109,132),profile["terminal_symbol"],42,22,PURPLE,bold=True,mono=True)
    if profile.get("name") != BASE_PROFILE["name"]:
        replace(d,(118,81,1195,133),profile["name"],50,30,PRIMARY,bold=True,mono=True)
    if profile.get("roles") != BASE_PROFILE["roles"]:
        replace(d,(51,136,1218,163)," | ".join(profile["roles"]),23,14,HEADING)
    if profile.get("tagline") != BASE_PROFILE["tagline"]:
        # The original animated cursor is after the original tagline.
        replace(d,(51,173,1218,197),profile["tagline"],17,12,HEADING,bold=True,mono=True)

def about(frame, cfg):
    d=ImageDraw.Draw(frame); a=cfg["about_me"]; f=cfg["focus_areas"]
    if a.get("title") != BASE_ABOUT["title"]:
        replace(d,(50,294,356,320),a["title"],23,15,HEADING,bold=True)
    if a.get("description") != BASE_ABOUT["description"]:
        replace(d,(50,327,360,481),a["description"],15,11,SECONDARY,lines=9)
    if f.get("title") != BASE_FOCUS["title"]:
        replace(d,(50,500,356,525),f["title"],22,14,HEADING,bold=True)
    if f.get("items") != BASE_FOCUS["items"]:
        d.rectangle((49,530,359,635),fill=PANEL)
        for i,item in enumerate(f.get("items",[])[:5]):
            y=531+i*21
            d.ellipse((50,y+3,58,y+11),fill=PURPLE)
            fitted(d,item,(66,y,359,y+20),15,11,SECONDARY)

def project(frame, idx, item, section, status_colors):
    d=ImageDraw.Draw(frame)
    x=(394,789,1184)[idx]
    baseline=BASE_PROJECTS[idx]
    if idx==0 and section.get("title")!="Featured Projects":
        replace(d,(396,284,776,309),section["title"],23,14,HEADING,BACK,bold=True)
    def changed(keys):
        return any(item.get(k)!=baseline.get(k) for k in keys)
    if changed(("title","subtitle")):
        title=" ".join(v for v in (item.get("title"),item.get("subtitle")) if v)
        replace(d,(x+13,487,x+374,533),title,19,14,PRIMARY,CARD,bold=True,lines=2)
    if changed(("description",)):
        replace(d,(x+13,539,x+374,579),item["description"],15,10,SECONDARY,CARD,lines=2)
    if changed(("technologies",)):
        replace(d,(x+13,581,x+374,610)," · ".join(item["technologies"]),13,10,HEADING,CARD,lines=2)
    if changed(("status",)):
        d.rectangle((x+10,613,x+338,635),fill=CARD)
        color=status_colors.get(item["status"],MUTED)
        d.ellipse((x+13,619,x+21,627),fill=color)
        fitted(d,item["status"],(x+28,616,x+338,635),13,10,color,bold=True)

def statistics(frame, data):
    d=ImageDraw.Draw(frame)
    stats=data.get("stats",{})
    # Preserve the card shapes and labels. Replace only changing values.
    for key,box,old in [
        ("repositories",(57,725,188,749),3),
        ("commits",(210,725,339,749),66),
        ("stars",(57,780,188,805),0),
        ("forks",(210,780,339,805),0),
    ]:
        val=stats.get(key)
        if val!=old:
            bg=frame.getpixel((box[2]-1,box[3]-1))
            replace(d,box,f"{val:,}" if isinstance(val,int) else str(val or "N/A"),24,14,PRIMARY,bg,bold=True)
    languages=[i for i in data.get("languages",[]) if i.get("bytes",0)>0]
    if languages:
        d.rectangle((385,723,739,807),fill=PANEL)
        total=sum(i["bytes"] for i in languages)
        start=-90
        for i in languages:
            end=start+360*i["bytes"]/total
            d.pieslice((489,730,563,804),start,end,fill=i.get("color",PURPLE))
            start=end
        d.ellipse((500,741,552,793),fill=PANEL)
        top=max(languages,key=lambda i:i["bytes"])
        d.text((526,767),f'{top["bytes"]/total:.0%}',font=font(12,True),fill=PRIMARY,anchor="mm")
        for idx,i in enumerate(sorted(languages,key=lambda i:i["bytes"],reverse=True)[:3]):
            y=730+idx*23
            d.ellipse((584,y+3,592,y+11),fill=i.get("color",PURPLE))
            fitted(d,f'{i["name"]} {i["bytes"]/total:.0%}',(599,y,743,y+20),11,9,SECONDARY)
    replace(d,(600,807,744,823),"Live GitHub metrics",10,9,MUTED,PANEL)

def contributions(frame, data, metric_cfg):
    d=ImageDraw.Draw(frame)
    days=data.get("contributions",{}).get("days") or []
    weeks=int(metric_cfg.get("contributions",{}).get("display_weeks",12))
    # Approved single-screen design and user preference are twelve weeks.
    weeks=max(1,min(12,weeks))
    d.rectangle((780,710,1556,823),fill=PANEL)
    if not days:
        d.text((782,755),"Contribution data unavailable",font=font(14),fill=MUTED,anchor="lt")
        return
    daily=defaultdict(int)
    for item in days:
        day=date.fromisoformat(item["date"])
        daily[day-timedelta(days=day.weekday())]+=int(item["count"])
    latest=max(date.fromisoformat(i["date"]) for i in days)
    latest-=timedelta(days=latest.weekday())
    seq=[latest-timedelta(weeks=weeks-1-i) for i in range(weeks)]
    values=[daily.get(day,0) for day in seq]
    axis=max(max(values),1)
    x0,x1,y0,y1=781,1548,715,790
    for y in (725,751,777):
        d.line((x0,y,x1,y),fill="#342746",width=1)
    for idx,(day,val) in enumerate(zip(seq,values)):
        slot=(x1-x0)/weeks
        mid=x0+slot*(idx+.5)
        w=min(23,slot*.42)
        if val:
            h=max(3,round((y1-y0)*val/axis))
            d.rounded_rectangle((round(mid-w/2),y1-h,round(mid+w/2),y1),radius=4,fill=PURPLE)
            d.text((round(mid),y1-h-3),str(val),font=font(10,True),fill=HEADING,anchor="ms")
        else:
            d.rounded_rectangle((round(mid-w/2),y1-2,round(mid+w/2),y1),radius=1,fill="#40265E")
        d.text((round(mid),795),day.strftime("%m/%d"),font=font(9),fill=MUTED,anchor="mt")
    d.text((782,816),f"{weeks}-week total: {sum(values):,} contributions  ·  Automatically refreshed",font=font(10),fill=MUTED,anchor="ls")

# V2.1: contact cards and footer only. The approved master artwork and
# every other crop remain unchanged; the workflow regenerates these too.
def social_card(name):
    linkedin = name == "v2-social-linkedin.png"
    accent = "#75C8FA" if linkedin else "#CAA5F4"
    im = Image.new("RGB", (765, 62), BACK)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 3, 762, 58), radius=9, fill=PANEL, outline="#50376F", width=2)
    d.rounded_rectangle((14, 12, 51, 49), radius=8, fill="#151C33" if linkedin else "#21172F", outline=accent, width=1)
    if linkedin:
        d.text((32, 31), "in", font=font(22, True), fill=accent, anchor="mm")
    else:
        d.text((32, 31), "</>", font=font(14, True, True), fill=accent, anchor="mm")
    d.text((66, 12), "LinkedIn" if linkedin else "GitHub", font=font(22, True), fill=PRIMARY, anchor="lt")
    d.text((66, 37), "Professional Network" if linkedin else "Projects & Repositories", font=font(13), fill=MUTED, anchor="lt")
    d.rounded_rectangle((705, 15, 749, 47), radius=7, outline="#3E2C55", fill="#1B172C")
    d.line((721, 36, 733, 24), fill=accent, width=2)
    d.line((725, 24, 733, 24, 733, 32), fill=accent, width=2)
    return im

def motion_footer(source):
    # Retain the original waveform, now inset in a dark finished border.
    im = Image.new("RGB", (1537, 26), BACK)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, 1534, 23), radius=8, fill=PANEL, outline="#35254E", width=1)
    wave = source.resize((1512, 11), Image.Resampling.LANCZOS)
    im.paste(wave, (12, 7))
    return im

def save_animation(name, frames, times):
    frames[0].save(ASSETS/name,save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=1,optimize=True)

def main(preview=None):
    source=Image.open(MASTER_PNG).convert("RGB")
    profile=load("profile.json"); about_cfg=load("about-me.json")
    project_cfg=load("projects.json"); metrics=load("metrics-data.json"); metrics_cfg=load("metrics.json")
    project_map={p["id"]:p for p in project_cfg["projects"]}
    # No new artwork is invented for a different project ID. Existing editable
    # text, description, technologies and status can be changed in place.
    for key in IDS:
        if key not in project_map:
            raise KeyError(f"Approved project '{key}' is missing from projects.json")
    static=source.copy()
    about(static,about_cfg); statistics(static,metrics); contributions(static,metrics,metrics_cfg)
    for name,box in REGIONS.items():
        if name.endswith(".png"):
            (social_card(name) if name.startswith("v2-social-") else static.crop(box)).save(ASSETS/name,optimize=True)
    anim_names=[name for name in REGIONS if name.endswith(".gif")]
    digest=hashlib.sha256()
    for path in (MASTER_GIF, Path(__file__), CONFIG/"profile.json", CONFIG/"projects.json"):
        digest.update(path.read_bytes())
    fingerprint=digest.hexdigest()
    old={}
    if STATE.is_file():
        try: old=json.loads(STATE.read_text(encoding="utf-8"))
        except (ValueError,OSError): pass
    if old.get("fingerprint")!=fingerprint or any(not (ASSETS/n).is_file() for n in anim_names):
        outputs={n:[] for n in anim_names}; times=[]
        with Image.open(MASTER_GIF) as movie:
            for frame in ImageSequence.Iterator(movie):
                times.append(frame.info.get("duration",80))
                rgb=frame.convert("RGB")
                header(rgb,profile)
                for idx,key in enumerate(IDS):
                    project(rgb,idx,project_map[key],project_cfg["section"],project_cfg["status_colors"])
                for n in anim_names:
                    crop = rgb.crop(REGIONS[n])
                    outputs[n].append(motion_footer(crop) if n == "v2-profile-footer.gif" else crop)
        for name,frames in outputs.items():
            save_animation(name,frames,times)
        STATE.write_text(json.dumps({"fingerprint":fingerprint},indent=2)+"\n",encoding="utf-8")
    if preview:
        # A light-mode proof of the snug README rows; GitHub may add line spacing.
        rows = [list(REGIONS)[:1], list(REGIONS)[1:9], list(REGIONS)[9:13],
                list(REGIONS)[13:15], list(REGIONS)[15:17], list(REGIONS)[17:]]
        board_width = 1537
        composed = []
        for names in rows:
            images = [Image.open(ASSETS/n).convert("RGB") for n in names]
            total_width = sum(im.width for im in images)
            resized = [im.resize((round(im.width*board_width/total_width),
                       round(im.height*board_width/total_width)), Image.Resampling.LANCZOS)
                       for im in images]
            row = Image.new("RGB", (board_width, max(im.height for im in resized)), BACK)
            x=0
            for im in resized:
                row.paste(im, (x, 0))
                x += im.width
            composed.append(row)
        proof = Image.new("RGB", (board_width+48, sum(im.height for im in composed)+48), "#FFFFFF")
        y=24
        for row in composed:
            proof.paste(row,(24,y))
            y+=row.height
        proof.save(preview)
    print(f"Generated {len(REGIONS)} approved V2 sections; live metric commits: {metrics.get('stats',{}).get('commits')}")

if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--preview",type=Path)
    args=cli.parse_args()
    main(args.preview)
