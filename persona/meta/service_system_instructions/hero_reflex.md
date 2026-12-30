## hero_reflex

Domains that administer hero_reflex itself: its health, status, settings, own jobs and log. Use them only when the request explicitly asks about hero_reflex itself; never as a step of ordinary work done with it. One request may need one or several of them.

- ai_profile
  - the AI run profiles hero_reflex composes flows with: per-step models, passes, repair rounds and checks; list, edit, rename, delete, switch, restore the premade ones, and apply a profile's models to the router
- cache
  - the cache of requests hero_reflex already turned into flows: look up what a request would hit, see hits and saved cost, retire or clear entries
- system
  - admin functions of hero_reflex itself: status, limits, stats, settings, recovery, reset and the agent guide
