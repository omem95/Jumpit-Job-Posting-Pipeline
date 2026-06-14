import json
from unittest.mock import patch

import pytest

from src.job_pipeline.extractors.jumpit import (
    fetch_all_jumpit_postings,
    fetch_jumpit_postings,
)


class MockResponse:
    def __init__(self, data):
        if isinstance(data, str):
            self.text = data
        else:
            self.text = json.dumps(data, ensure_ascii=False)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        return self.text.encode("utf-8")


def test_fetch_jumpit_postings_with_mock_response():
    api_response = {
        "message": "positions loaded",
        "status": 200,
        "code": "P004",
        "result": {
            "positions": [
                {
                    "id": 12345,
                    "title": "Backend Developer",
                    "companyName": "Greenbyte Labs",
                    "techStacks": ["Python", "SQL"],
                    "minCareer": 3,
                    "maxCareer": 5,
                    "closedAt": "2026-06-15T23:59:59",
                    "locations": ["Seoul Gangnam-gu"],
                    "jobCategory": "Server/Backend Developer",
                }
            ]
        },
    }
    detail_html = """
    <html>
      <body>
        <h2>포지션 상세 정보</h2>
        <p>기술스택</p>
        <span>Python</span>
        <p>주요업무</p>
        <div>Build backend APIs</div>
        <p>자격요건</p>
        <div>Python experience</div>
        <p>우대사항</p>
        <div>SQL experience</div>
        <p>복지 및 혜택</p>
        <div>Flexible working hours</div>
        <p>포지션 경력/학력/마감일/근무지역 정보</p>
        <p>경력</p>
        <div>경력 3~5년</div>
        <p>학력</p>
        <div>Bachelor degree or equivalent</div>
        <p>마감일</p>
      </body>
    </html>
    """

    with patch(
        "src.job_pipeline.extractors.jumpit.urlopen",
        side_effect=[MockResponse(api_response), MockResponse(detail_html)],
    ), patch("src.job_pipeline.extractors.jumpit.time.sleep"):
        result = fetch_jumpit_postings(limit=1)

    assert len(result) == 1
    assert result[0]["title"] == "Backend Developer"
    assert result[0]["company_name"] == "Greenbyte Labs"
    assert result[0]["tech_stack"] == ["Python", "SQL"]
    assert result[0]["career"] == "경력 3~5년"
    assert result[0]["posting_id"] == "12345"
    assert result[0]["posting_url"] == "https://jumpit.saramin.co.kr/position/12345"
    assert result[0]["job_description"] == "Build backend APIs"
    assert result[0]["minimum_qualifications"] == "Python experience"
    assert result[0]["preferred_qualifications"] == "SQL experience"
    assert result[0]["benefits"] == "Flexible working hours"
    assert result[0]["education"] == "Bachelor degree or equivalent"


def test_fetch_jumpit_postings_raises_when_no_positions_found():
    api_response = {"result": {"positions": []}}

    with patch(
        "src.job_pipeline.extractors.jumpit.urlopen",
        return_value=MockResponse(api_response),
    ):
        with pytest.raises(RuntimeError, match="No Jumpit positions"):
            fetch_jumpit_postings(limit=1)


def test_fetch_all_jumpit_postings_reads_multiple_scroll_pages():
    first_response = {
        "result": {
            "positions": [
                {
                    "id": 12345,
                    "title": "Backend Developer",
                    "companyName": "Greenbyte Labs",
                    "techStacks": ["Python"],
                    "minCareer": 3,
                    "maxCareer": 5,
                    "locations": ["Seoul Gangnam-gu"],
                    "jobCategory": "Server/Backend Developer",
                }
            ]
        },
    }
    second_response = {
        "result": {
            "positions": [
                {
                    "id": 12346,
                    "title": "Frontend Developer",
                    "companyName": "Nexora Studio",
                    "techStacks": ["React"],
                    "minCareer": 1,
                    "maxCareer": 3,
                    "locations": ["Seoul Mapo-gu"],
                    "jobCategory": "Frontend Developer",
                }
            ]
        },
    }
    empty_response = {"result": {"positions": []}}
    detail_html = """
    <html>
      <body>
        <p>주요업무</p>
        <div>Build product features</div>
        <p>자격요건</p>
        <div>Development experience</div>
        <p>우대사항</p>
        <div>Cloud experience</div>
      </body>
    </html>
    """

    with patch(
        "src.job_pipeline.extractors.jumpit.urlopen",
        side_effect=[
            MockResponse(first_response),
            MockResponse(second_response),
            MockResponse(empty_response),
            MockResponse(detail_html),
            MockResponse(detail_html),
        ],
    ), patch("src.job_pipeline.extractors.jumpit.time.sleep"):
        result = fetch_all_jumpit_postings(max_scroll_requests=3)

    assert len(result) == 2
    assert result[0]["posting_id"] == "12345"
    assert result[1]["posting_id"] == "12346"
    assert result[0]["job_description"] == "Build product features"
