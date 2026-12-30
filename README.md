# blood_reflex

hero_reflex written in Blood: it turns a request into a checked flow and runs it. It has the same schemas, method ids and stored rows as the Rust service, so callers cannot tell them apart. **It is not finished: do not run it in place of hero_reflex yet.**

| Domain | State |
|---|---|
| skills, ai_profile | done |
| system | done, except recover and reset |
| schedule | cron lines and the schedules themselves; nothing starts a run yet |
| research | the tree, the search and the contracts of the catalog |
| define | done, except the formats jsflow and pyflow and the library of checked flows (flow_check, flow_checked_*) |
| check | the compiler: flows, documents, expressions, types; plans are signed and stored. Not yet: repair by a model, completion |
| logging, eventmgt | done, not yet compared with Rust |
| run, compose, cache, coordinator, intent_gen | the stored rows only |

A method that is not written yet answers with error -32601.

## Build and test

    make build                          # target/hreflex
    make check
    blood test server/schedule_tests.blood
    compatibility_test/compare.py       # the same calls to the running hero_reflex and to this one
    compatibility_test/flows.py         # every stored flow, its text compared byte for byte
    compatibility_test/checks.py --broken   # every stored flow checked by both, also with a mistake put in
    compatibility_test/changes.py       # the same changes of test flows in both; it deletes them again
    compatibility_test/plans.py         # the plans that Rust stored, against those made here

The comparisons need a running hero_reflex and hero_router, and `../blood_router/target/hrouter`. They start this service as `test_blood_reflex` with a new database and remove that again.

## Where it differs from Rust

- The text of an error in broken JSON or OTOML, and of a word that is not one of a list, is shorter. Code and place are the same.
- A signing key (`plan.key`) that is there and cannot be read stops the start. Rust writes a new one, and all stored plans are void.
