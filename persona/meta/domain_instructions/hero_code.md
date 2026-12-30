## collections

A collection is addressed by its name AND its type. `elements` takes
`collection_name` and `collection_type`, `find` takes `name` and
`collection_type`, `get` takes a `sid`. A request that works on one collection
(show its files, read its pages, open the deck) must say which one.

- Use the collection name the request gives, as a literal. Never guess a name,
  never use '', 'default' or a type word ('docs', 'slides') as the name.
- If the request does not name the collection, declare
  `input collection_name: string` with no default: the user is then asked to
  name it. Do not pick one from a list for them.
- The type is one of docs, md, slides, persona, meeting, skills, data. Map the
  request's words: presentation or deck → slides, book or document → docs,
  notes → md. If the type is not clear either, it is an input too:
  `input collection_type: string`, no default.
- To show which collections exist, call `list` (all collections of one type,
  with their paths), `registered` (every registered collection, optionally of
  one type, with its sid and state) or `list_types` (the types). Use these when
  the request asks what exists, never to choose a collection the user did not
  name.
- This domain returns names and paths, not file content: read a collection's
  files with hero_code `file`.

> A collection is named by its name and its type (docs, md, slides, persona,
> meeting, skills, data). To see which exist, ask "list the slides collections"
> or "list all collections", then ask again naming the one you want.
