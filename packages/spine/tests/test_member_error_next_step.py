"""Follow the member error page's report-form link in the supported API-only run."""
from html.parser import HTMLParser


class ReportFormLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href = None
        self.destinations = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")

    def handle_data(self, data):
        if self.href and data.strip() == "Go to the report form":
            self.destinations.append(self.href)

    def handle_endtag(self, tag):
        if tag == "a":
            self.href = None
