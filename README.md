# blood_reflex

hero_reflex written in Blood: it turns a request into a checked flow and runs it. It has the same schemas, method ids and stored rows as the Rust service, so callers cannot tell them apart. **It is not finished: do not run it in place of hero_reflex yet.**

| Domain | State |
|---|---|
| skills, ai_profile | done |
| system | done, except recover and reset |
| schedule | cron lines and the schedules themselves; nothing starts a run yet |
| research | the tree and the search of the catalog |
| define | flows as OTOML and JSON, export, conversion, revisions, callers |
| check | the list of diagnostic codes |
| run, compose, cache, coordinator, intent_gen, logging, eventmgt | the stored rows only |

A method that is not written yet answers with error -32601.

## Build and test

    make build                          # target/hreflex
    make check
    blood test server/schedule_tests.blood
    compatibility_test/compare.py       # the same calls to the running hero_reflex and to this one
    compatibility_test/flows.py         # every stored flow, its text compared byte for byte

The two comparisons need a running hero_reflex and hero_router, and `../blood_router/target/hrouter`. They start this service as `test_blood_reflex` with a new database and remove that again.
