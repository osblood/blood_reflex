## hero_directory

The directory of users, Hero-OS nodes, services and who may reach what, plus digital identity, signatures and encryption. Create and manage identities and the secure keys that sign for them, sign and verify data, request and approve signatures, and encrypt or decrypt for named recipients.

- directory
  - add and change users, Hero-OS nodes, services profiles and their groups, set who may ssh in or call which services, and check access or whose a key is
  - join a shared directory, import or export it, and find records with an invalid signature
  - the shared directory across your Hero-OSes; which other routers may call this one router is hero_router remoting
- sign
  - sign data and verify signatures, and run signing requests that others approve
- encrypt
  - encrypt for recipients and decrypt
- master
  - create, lock, unlock, retire, export and import the main identities
- work
  - create, enrol, approve and revoke the working keys that do the daily signing
- policy
  - read, change and distribute the signing policy and which peers are trusted
