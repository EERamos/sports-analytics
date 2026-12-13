# Sports Analytics

Sports data science by **Eduardo Ramos, CFA** — quant methods applied to
Formula 1, football, NBA, NFL and MLB.

Every analysis is reproducible: source data, code, charts and cut-off date
included. If it cannot be reproduced, it is not published.

| Folder | Sport | Main data source |
|---|---|---|
| `f1/` | Formula 1 | FastF1 (telemetry, lap times, tyres, weather) |
| `football/` | Football | StatsBomb open data + mplsoccer (xG, shot/pass maps) |
| `nba/` | NBA | nba_api (shot charts, play-by-play) |
| `nfl/` | NFL | nflverse (play-by-play, EPA, win probability) |
| `mlb/` | MLB | pybaseball / Statcast |

Specialist analyst definitions live in `agents/`, including an editor/QA
agent that verifies every figure before publication. Nothing is published
without human approval.

Data is used with attribution under each source's license (StatsBomb open
data is non-commercial; FastF1 and nba_api are unofficial).
