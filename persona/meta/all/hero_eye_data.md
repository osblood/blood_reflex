## hero_eye_data

The raw live data feeds behind the Hero Eye console: vessels, aircraft, fires, places, map tiles, street imagery, traffic and weather, plus metering of the data providers. For the map itself use hero_eye_ui.

- ais
  - raw live vessel stream
- flights
  - raw live aircraft data
- firms
  - raw active fire detections
- cctv
  - raw list of traffic cameras that need a provider key, with their views (the camera catalog of the map is hero_eye_ui camera)
- google_places
  - place search and address geocoding
- google_tiles
  - 3D map tiles
- streetview
  - street-level imagery and metadata
- tomtom
  - traffic flow data and map tiles
- windy
  - weather webcams and point forecasts
- ask
  - place-based questions routed to the right data feed
- openai
  - voice session brokering for realtime commands
