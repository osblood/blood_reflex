## hero_forge_api_server

Domains that administer hero_forge_api_server itself: its health, status, settings, own jobs and log. Use them only when the request explicitly asks about hero_forge_api_server itself; never as a step of ordinary work done with it. One request may need one or several of them.

- system
  - admin function of the forge connection itself: check that it is up and answering
- oauth
  - manage OAuth2 applications and exchange or refresh OAuth tokens on the forge
- usertoken
  - mint user tokens and run admin forge checks on behalf of a user token
