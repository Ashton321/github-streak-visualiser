import requests
import re
from flask import Flask, render_template, request
from bs4 import BeautifulSoup

app = Flask(__name__)

def get_requests(username: str):
    url = f"https://github.com/users/{username}/contributions"
    header = {"X-Requested-With": "XMLHttpRequest"}
    return requests.get(url, headers=header).text

def parse_contributions(html) -> dict:
    soup = BeautifulSoup(html, 'html.parser')
    days = soup.find_all('td', {'data-date': True})
    result = {}
    for day in days:
        date = day['data-date']
        tooltip = day.find_next_sibling('tool-tip')
        if tooltip.text.startswith("No"):
            count = 0
        else:
            count = int(re.findall(r'(\d+)', tooltip.text)[0])
        result[date] = count
    return result

@app.route('/', methods=['GET', 'POST'])
def index():
    contributions = {}
    username = ''
    weeks = []  # move this here so it always exists
    
    if request.method == 'POST':
        username = request.form['username']
        html = get_requests(username)
        contributions = parse_contributions(html)
        
        week = []
        for date, count in contributions.items():
            week.append((date, count))
            if len(week) == 7:
                weeks.append(week)
                week = []
        if week: 
            weeks.append(week)
        
    return render_template('index.html', contributions=contributions, username=username, weeks=weeks)

if __name__ == '__main__':
    app.run(debug=True)