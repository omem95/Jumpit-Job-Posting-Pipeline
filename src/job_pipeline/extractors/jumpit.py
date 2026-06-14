import json
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


JUMPIT_POSITIONS_API_BASE_URL = "https://jumpit-api.saramin.co.kr/api/positions"
JUMPIT_POSITION_URL_PREFIX = "https://jumpit.saramin.co.kr/position"
REQUEST_TIMEOUT_SECONDS = 10
REQUEST_SLEEP_SECONDS = 1
USER_AGENT = "job-pipeline-study/0.1"


class _VisibleTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self._ignored_tag_depth = 0
        self.texts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self._ignored_tag_depth += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self._ignored_tag_depth > 0:
            self._ignored_tag_depth -= 1

    def handle_data(self, data):
        if self._ignored_tag_depth > 0:
            return

        text = " ".join(data.split())

        if text:
            self.texts.append(text)


def fetch_jumpit_postings(limit: int = 10) -> list[dict]:
    if limit < 1:
        raise ValueError("limit must be greater than 0")

    positions = _fetch_positions_from_scroll(max_scroll_requests=20, limit=limit)

    if not positions:
        raise RuntimeError("No Jumpit positions were found in the API response.")

    return [_convert_position_to_raw_posting(position) for position in positions]


def fetch_all_jumpit_postings(max_scroll_requests: int = 20) -> list[dict]:
    if max_scroll_requests < 1:
        raise ValueError("max_scroll_requests must be greater than 0")

    positions = _fetch_positions_from_scroll(max_scroll_requests=max_scroll_requests)

    if not positions:
        raise RuntimeError("No Jumpit positions were found in the API response.")

    return [_convert_position_to_raw_posting(position) for position in positions]


def _fetch_text(url: str) -> str:
    request = Request(url, headers={"User-Agent": USER_AGENT})

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return response.read().decode("utf-8")
    except HTTPError as error:
        message = f"Jumpit request failed with HTTP {error.code}: {url}"
        raise RuntimeError(message) from error
    except URLError as error:
        raise RuntimeError(f"Jumpit request failed: {url} ({error.reason})") from error


def _fetch_json(url: str) -> dict:
    text = _fetch_text(url)

    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Jumpit API response was not valid JSON: {url}") from error


def _fetch_positions_from_scroll(
    max_scroll_requests: int,
    limit: int | None = None,
) -> list[dict]:
    positions = []

    for page in range(1, max_scroll_requests + 1):
        time.sleep(REQUEST_SLEEP_SECONDS)
        url = _build_positions_api_url(page)
        response = _fetch_json(url)
        page_positions = response.get("result", {}).get("positions", [])

        if not page_positions:
            break

        positions.extend(page_positions)

        if limit is not None and len(positions) >= limit:
            return positions[:limit]

    return positions


def _build_positions_api_url(page: int) -> str:
    query = urlencode(
        {
            "sort": "popular",
            "highlight": "false",
            "page": page,
        }
    )
    return f"{JUMPIT_POSITIONS_API_BASE_URL}?{query}"


def _convert_position_to_raw_posting(position: dict) -> dict:
    posting_id = str(position.get("id", ""))

    if not posting_id:
        raise RuntimeError("Jumpit position did not contain an id.")

    detail = _fetch_posting_detail(posting_id)

    return {
        "title": position.get("title", ""),
        "company_name": position.get("companyName", ""),
        "tech_stack": position.get("techStacks", []),
        "job_description": detail["job_description"],
        "minimum_qualifications": detail["minimum_qualifications"],
        "preferred_qualifications": detail["preferred_qualifications"],
        "benefits": detail["benefits"],
        "hiring_process": detail["hiring_process"],
        "career": _format_career(position),
        "education": detail["education"],
        "end_date": position.get("closedAt", ""),
        "work_location": _format_locations(position.get("locations", [])),
        "posting_url": f"{JUMPIT_POSITION_URL_PREFIX}/{posting_id}",
        "posting_id": posting_id,
        "collection_time": datetime.now(timezone.utc).isoformat(),
        "job_category": position.get("jobCategory", ""),
    }


def _fetch_posting_detail(posting_id: str) -> dict:
    time.sleep(REQUEST_SLEEP_SECONDS)
    url = f"{JUMPIT_POSITION_URL_PREFIX}/{posting_id}"
    html = _fetch_text(url)
    return _parse_posting_detail(html)


def _parse_posting_detail(html: str) -> dict:
    parser = _VisibleTextParser()
    parser.feed(html)
    texts = parser.texts

    return {
        "job_description": _extract_section(texts, ["주요업무", "주요 업무"]),
        "minimum_qualifications": _extract_section(texts, ["자격요건", "자격 요건"]),
        "preferred_qualifications": _extract_section(texts, ["우대사항", "우대 사항"]),
        "benefits": _extract_section(texts, ["복지 및 혜택"]),
        "hiring_process": _extract_section(texts, ["채용절차", "채용 절차"]),
        "education": _extract_section(texts, ["학력"]),
    }


def _extract_section(texts: list[str], start_labels: list[str]) -> str:
    stop_labels = {
        "기술스택",
        "주요업무",
        "주요 업무",
        "자격요건",
        "자격 요건",
        "우대사항",
        "우대 사항",
        "복지 및 혜택",
        "채용절차",
        "채용 절차",
        "포지션 경력/학력/마감일/근무지역 정보",
        "경력",
        "학력",
        "마감일",
        "근무지역",
        "기업/서비스 소개",
        "기업 아티클",
    }

    start_index = None

    for index, text in enumerate(texts):
        if text in start_labels:
            start_index = index + 1
            break

    if start_index is None:
        return ""

    section_texts = []

    for text in texts[start_index:]:
        if text in stop_labels:
            break

        section_texts.append(text)

    return "\n".join(section_texts).strip()


def _format_career(position: dict) -> str:
    min_career = position.get("minCareer")
    max_career = position.get("maxCareer")

    if min_career is None and max_career is None:
        return "경력무관"

    if min_career == 0 and max_career == 0:
        return "신입"

    if min_career is None:
        min_career = 0

    if max_career is None:
        max_career = min_career

    return f"경력 {min_career}~{max_career}년"


def _format_locations(locations) -> str:
    if isinstance(locations, str):
        return locations

    if not isinstance(locations, list):
        return ""

    return ", ".join(str(location) for location in locations if str(location).strip())
