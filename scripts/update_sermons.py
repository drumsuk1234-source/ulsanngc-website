"""유튜브 채널의 최근 '주일설교' 영상을 sermons.json으로 저장한다.
홈페이지 '최근 설교' 칸이 이 파일을 읽어 자동으로 바뀐다.
GitHub Actions(.github/workflows/sermons.yml)가 몇 시간마다 실행한다."""
import json, re, html, datetime, urllib.request, pathlib

CHANNEL = "UClSsFX7lIwOb3t6jSRl1JYw"   # 울산다음세대교회 유튜브
KEEP = ("주일설교", "주일 연합예배", "성탄주일 연합예배")   # 제목에 이 말 중 하나가 있는 영상만 (쇼츠 제외)
OUT = pathlib.Path(__file__).resolve().parent.parent / "sermons.json"

url = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}"
xml = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8")

items = []
for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
    title = html.unescape(re.search(r"<title>(.*?)</title>", e, re.S).group(1)).strip()
    if not any(k in title for k in KEEP) or "#shorts" in title.lower():
        continue
    vid = re.search(r"<yt:videoId>(.*?)</yt:videoId>", e).group(1)
    pub = datetime.date.fromisoformat(re.search(r"<published>(\d{4}-\d{2}-\d{2})", e).group(1))
    sunday = pub - datetime.timedelta(days=(pub.weekday() + 1) % 7)   # 올린 날 기준 그 주일
    parts = [p.strip() for p in title.split("|")]
    items.append({
        "id": vid,
        "date": sunday.isoformat(),
        "title": parts[0],
        "text": parts[1] if len(parts) > 1 else "",
        "url": f"https://youtu.be/{vid}",
    })

items.sort(key=lambda x: x["date"], reverse=True)
if items:   # 비어 있으면(유튜브 오류 등) 기존 파일을 그대로 둔다
    OUT.write_text(json.dumps(items[:6], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(items), "sermons")
